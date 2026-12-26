from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='MessageCheck',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('text', models.TextField(verbose_name='متن پیام ورودی')),
                ('is_spam', models.BooleanField(verbose_name='نتیجه تشخیص')),
                ('spam_probability', models.FloatField(verbose_name='درصد احتمال اسپم')),
                ('checked_at', models.DateTimeField(auto_now_add=True, verbose_name='زمان بررسی')),
            ],
            options={
                'verbose_name': 'پیام بررسی‌شده',
                'verbose_name_plural': 'تاریخچه بررسی پیام‌ها',
                'ordering': ['-checked_at'],
            },
        ),
        migrations.CreateModel(
            name='TrainingSample',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('text', models.TextField(verbose_name='متن پیام آموزشی')),
                ('is_spam', models.BooleanField(default=False, verbose_name='آیا اسپم است؟')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')),
            ],
            options={
                'verbose_name': 'داده آموزشی',
                'verbose_name_plural': 'داده‌های آموزشی (SQLite)',
                'ordering': ['-created_at'],
            },
        ),
    ]
