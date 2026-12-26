import math
import re
from collections import Counter
from django.core.management import call_command
from django.db.utils import OperationalError
from .models import TrainingSample

# داده‌های اولیه برای پر کردن خودکار SQLite در اولین اجرا
INITIAL_SAMPLES = [
    ('تبریک! شما برنده جایزه ۵۰ میلیون تومانی شدید. همین الان روی لینک کلیک کنید http://win-prize.ir', True),
    ('کسب درآمد تضمینی روزانه ۱۰ میلیون تومان در منزل بدون سرمایه! عضویت فوری در کانال', True),
    ('فوری: حساب بانکی شما مسدود شد. جهت فعال‌سازی مجدد اطلاعات کارت خود را وارد نمایید', True),
    ('حراج استثنایی ۹۰ درصد تخفیف فقط تا امشب! خرید گوشی آیفون با قیمت باور نکردنی', True),
    ('وام فوری بدون ضامن و چک در ۲ ساعت! همین حالا عدد ۱ را ارسال کنید', True),
    ('شارژ رایگان ایرانسل و همراه اول با نصب اپلیکیشن ویژه ما دریافت کنید', True),
    ('Congratulations! You won a $1000 gift card. Claim your prize now at bit.ly/claim-now', True),
    ('URGENT: Verify your bank account password immediately to avoid suspension', True),
    ('Limited time offer! Buy 1 get 3 free, click here now!!!', True),
    ('قرعه‌کشی بزرگ عیدانه: برنده خودرو شوید فقط با ارسال کد تایید', True),
    ('سلام، کلاس هوش مصنوعی فردا ساعت ۱۰ در سالن شماره ۴ برگزار می‌شود.', False),
    ('لطفا فایل تمرین درس پایگاه داده را تا جمعه شب در سامانه دانشگاه آپلود کنید.', False),
    ('امروز ناهار ساعت ۱ در سلف دانشگاه هم را ببینیم؟', False),
    ('ممنون از ارسال جزوه، نکات بخش الگوریتم بیز خیلی واضح بود.', False),
    ('جلسه گروه پروژه ساعت ۴ عصر در کتابخانه مرکزی تشکیل می‌شود.', False),
    ('مامان گفت سر راه یه نون بربری و ماست بگیر بیار خونه.', False),
    ('Hi, please send me the project slides before tomorrow morning meeting.', False),
    ('Hey, are we still studying together for the AI midterm at the library?', False),
    ('فیش حقوقی این ماه شما صادر شد و در پرتال سازمانی قابل مشاهده است.', False),
    ('سفارش کتاب شما ثبت شد و فردا بین ساعت ۹ تا ۱۲ تحویل داده می‌شود.', False),
]


def ensure_seed_data():
    """اگر جدول داده‌های آموزشی SQLite خالی باشد، نمونه‌های اولیه را ذخیره می‌کند."""
    try:
        count = TrainingSample.objects.count()
    except OperationalError:
        call_command('migrate', verbosity=0)
        count = TrainingSample.objects.count()

    if count == 0:
        TrainingSample.objects.bulk_create([
            TrainingSample(text=text, is_spam=is_spam)
            for text, is_spam in INITIAL_SAMPLES
        ])


def tokenize(text: str) -> list[str]:
    """نرمال‌سازی و تبدیل متن پیام به لیست توکن‌ها (کلمات و الگوهای مهم)"""
    cleaned = text.lower().strip()
    cleaned = re.sub(r'https?://\S+|www\.\S+', ' token_url ', cleaned)
    cleaned = re.sub(r'\d+', ' token_number ', cleaned)
    if '!' in cleaned or '؟!' in cleaned:
        cleaned += ' token_exclaim '
    # استخراج کلمات فارسی و انگلیسی با طول حداقل ۲ کاراکتر
    tokens = re.findall(r'[a-zA-Zآ-ی_]{2,}', cleaned)
    return tokens


def classify_message(message_text: str) -> dict:
    """
    الگوریتم بیز ساده چندجمله‌ای (Multinomial Naive Bayes)
    آموزش مستقیم روی رکوردهای ذخیره‌شده در پایگاه‌داده SQLite
    """
    ensure_seed_data()
    samples = list(TrainingSample.objects.all())

    spam_word_counts = Counter()
    ham_word_counts = Counter()
    spam_docs = 0
    ham_docs = 0

    for sample in samples:
        tokens = tokenize(sample.text)
        if sample.is_spam:
            spam_docs += 1
            spam_word_counts.update(tokens)
        else:
            ham_docs += 1
            ham_word_counts.update(tokens)

    total_docs = max(spam_docs + ham_docs, 1)
    vocabulary = set(spam_word_counts.keys()) | set(ham_word_counts.keys())
    vocab_size = max(len(vocabulary), 1)

    total_spam_words = sum(spam_word_counts.values())
    total_ham_words = sum(ham_word_counts.values())
    alpha = 1.0  # هموارسازی لاپلاس (Laplace Smoothing)

    # احتمال پیشین (Prior Probability)
    log_prob_spam = math.log((spam_docs + 1) / (total_docs + 2))
    log_prob_ham = math.log((ham_docs + 1) / (total_docs + 2))

    input_tokens = tokenize(message_text)
    token_impacts = []

    for token in input_tokens:
        p_w_spam = (spam_word_counts[token] + alpha) / (total_spam_words + alpha * vocab_size)
        p_w_ham = (ham_word_counts[token] + alpha) / (total_ham_words + alpha * vocab_size)

        log_prob_spam += math.log(p_w_spam)
        log_prob_ham += math.log(p_w_ham)

        score = math.log(p_w_spam / p_w_ham)
        token_impacts.append({
            'token': token,
            'score': round(score, 3),
            'direction': 'اسپم' if score > 0 else 'عادی',
        })

    # تبدیل لگاریتم احتمال به درصد نرمال با روش Log-Sum-Exp
    max_log = max(log_prob_spam, log_prob_ham)
    exp_spam = math.exp(log_prob_spam - max_log)
    exp_ham = math.exp(log_prob_ham - max_log)
    spam_probability = (exp_spam / (exp_spam + exp_ham)) * 100.0
    ham_probability = 100.0 - spam_probability

    # مرتب‌سازی کلمات بر اساس بیشترین تاثیر در تصمیم‌گیری مدل
    unique_impacts = {}
    for item in token_impacts:
        if item['token'] not in unique_impacts:
            unique_impacts[item['token']] = item
    sorted_tokens = sorted(
        unique_impacts.values(),
        key=lambda x: abs(x['score']),
        reverse=True,
    )[:6]

    return {
        'is_spam': spam_probability >= 50.0,
        'spam_probability': round(spam_probability, 1),
        'ham_probability': round(ham_probability, 1),
        'top_tokens': sorted_tokens,
        'dataset_count': total_docs,
    }
