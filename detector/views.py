from django.shortcuts import redirect, render
from .ai_classifier import classify_message, ensure_seed_data
from .models import MessageCheck, TrainingSample


def index(request):
    """ویو اصلی: دریافت پیام از فرم، تشخیص اسپم با AI و نمایش داده‌های SQLite"""
    ensure_seed_data()
    result = None
    entered_text = ''
    status_message = None

    if request.method == 'POST':
        action = request.POST.get('action', 'classify')

        if action == 'classify':
            entered_text = request.POST.get('message_text', '').strip()
            if entered_text:
                result = classify_message(entered_text)
                MessageCheck.objects.create(
                    text=entered_text,
                    is_spam=result['is_spam'],
                    spam_probability=result['spam_probability'],
                )

        elif action == 'add_sample':
            sample_text = request.POST.get('sample_text', '').strip()
            sample_label = request.POST.get('sample_label', 'ham')
            if sample_text:
                TrainingSample.objects.create(
                    text=sample_text,
                    is_spam=(sample_label == 'spam'),
                )
                status_message = 'داده جدید با موفقیت در SQLite ذخیره و مدل به‌روزرسانی شد.'

        elif action == 'clear_history':
            MessageCheck.objects.all().delete()
            return redirect('index')

    total_samples = TrainingSample.objects.count()
    spam_samples = TrainingSample.objects.filter(is_spam=True).count()
    ham_samples = total_samples - spam_samples
    recent_checks = MessageCheck.objects.all()[:10]
    recent_samples = TrainingSample.objects.all()[:8]

    context = {
        'result': result,
        'entered_text': entered_text,
        'status_message': status_message,
        'recent_checks': recent_checks,
        'recent_samples': recent_samples,
        'total_samples': total_samples,
        'spam_samples': spam_samples,
        'ham_samples': ham_samples,
    }
    return render(request, 'detector/index.html', context)
