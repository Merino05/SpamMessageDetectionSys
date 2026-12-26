from django.contrib import admin
from .models import MessageCheck, TrainingSample


@admin.register(TrainingSample)
class TrainingSampleAdmin(admin.ModelAdmin):
    list_display = ('id', 'is_spam', 'short_text', 'created_at')
    list_filter = ('is_spam',)
    search_fields = ('text',)

    @admin.display(description='متن پیام')
    def short_text(self, obj):
        return obj.text[:60]


@admin.register(MessageCheck)
class MessageCheckAdmin(admin.ModelAdmin):
    list_display = ('id', 'is_spam', 'spam_probability', 'short_text', 'checked_at')
    list_filter = ('is_spam',)
    search_fields = ('text',)

    @admin.display(description='متن پیام')
    def short_text(self, obj):
        return obj.text[:60]
