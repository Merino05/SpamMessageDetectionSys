from django.db import models


class TrainingSample(models.Model):
    """جدول داده‌های آموزشی در SQLite برای آموزش الگوریتم هوش مصنوعی"""
    text = models.TextField(verbose_name='متن پیام آموزشی')
    is_spam = models.BooleanField(default=False, verbose_name='آیا اسپم است؟')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'داده آموزشی'
        verbose_name_plural = 'داده‌های آموزشی (SQLite)'

    def __str__(self):
        label = 'اسپم' if self.is_spam else 'عادی'
        return f'[{label}] {self.text[:45]}'


class MessageCheck(models.Model):
    """جدول ذخیره پیام‌های بررسی‌شده و خروجی مدل در SQLite"""
    text = models.TextField(verbose_name='متن پیام ورودی')
    is_spam = models.BooleanField(verbose_name='نتیجه تشخیص')
    spam_probability = models.FloatField(verbose_name='درصد احتمال اسپم')
    checked_at = models.DateTimeField(auto_now_add=True, verbose_name='زمان بررسی')

    class Meta:
        ordering = ['-checked_at']
        verbose_name = 'پیام بررسی‌شده'
        verbose_name_plural = 'تاریخچه بررسی پیام‌ها'

    def __str__(self):
        status = 'اسپم' if self.is_spam else 'عادی'
        return f'{status} ({self.spam_probability:.1f}%) - {self.text[:40]}'
