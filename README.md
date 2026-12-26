# پروژه دانشگاهی تشخیص پیام اسپم با Django و SQLite

این پروژه یک نمونه ساده و کامل برای درس هوش مصنوعی است که با فریم‌ورک **Django**، پایگاه‌داده پیش‌فرض **SQLite (`db.sqlite3`)** و الگوریتم **Multinomial Naive Bayes** پیاده‌سازی شده است.

## ساختار پروژه
- `detector/models.py`: تعریف دو جدول `TrainingSample` (داده‌های آموزشی) و `MessageCheck` (تاریخچه تشخیص‌ها) در SQLite
- `detector/ai_classifier.py`: پیاده‌سازی الگوریتم بیز ساده (Naive Bayes) بدون نیاز به کتابخانه جانبی و آموزش مستقیم از رکوردهای SQLite
- `detector/views.py`: دریافت پیام از کاربر، اجرای مدل هوش مصنوعی و ذخیره نتیجه در SQLite
- `detector/templates/detector/index.html`: صفحه رابط کاربری ساده (RTL فارسی)

## مراحل اجرا در سیستم خودتان

1. ایجاد و فعال‌سازی محیط مجازی (اختیاری ولی پیشنهادی):
```bash
python -m venv venv
# در ویندوز:
venv\Scripts\activate
# در مک و لینوکس:
source venv/bin/activate
```

2. نصب جنگو:
```bash
pip install -r requirements.txt
```

3. ساخت جداول پایگاه‌داده SQLite:
```bash
python manage.py makemigrations detector
python manage.py migrate
```

4. (اختیاری) ساخت کاربر ادمین برای مشاهده مستقیم SQLite در پنل مدیریت:
```bash
python manage.py createsuperuser
```

5. اجرای سرور پروژه:
```bash
python manage.py runserver
```

سپس مرورگر را باز کرده و به آدرس `http://127.0.0.1:8000/` بروید.
در اولین اجرا، ۲۰ پیام نمونه فارسی و انگلیسی به صورت خودکار در SQLite ثبت می‌شود و می‌توانید از طریق فرم صفحه یا پنل `/admin/` داده‌های جدید به SQLite اضافه کنید.
