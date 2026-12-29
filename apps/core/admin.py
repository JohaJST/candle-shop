from django.conf import settings
from django.contrib import admin
from django.contrib.admin.models import LogEntry
from django.utils.translation import gettext_lazy as _
from modeltranslation.admin import TranslationAdmin

from .models import SiteSettings

admin.site.site_header = "KE Candles"
admin.site.site_title = "KE Candles"
admin.site.index_title = _("Shop management")


def language_fieldsets(*fields):
    """Отдельный блок полей на каждый язык. Русский — основной — раскрыт."""
    order = sorted(settings.LANGUAGES, key=lambda item: item[0] != settings.MODELTRANSLATION_DEFAULT_LANGUAGE)
    return tuple(
        (
            label,
            {
                "fields": tuple(f"{field}_{code}" for field in fields),
                "classes": () if code == settings.MODELTRANSLATION_DEFAULT_LANGUAGE else ("collapse",),
            },
        )
        for code, label in order
    )


@admin.register(SiteSettings)
class SiteSettingsAdmin(TranslationAdmin):
    fieldsets = (
        (None, {"fields": ("telegram_channel", "order_username", "show_snow")}),
        *language_fieldsets(
            "hero_title", "hero_text", "about_title", "about_text", "delivery_text", "care_text", "city"
        ),
    )

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    """Журнал: кто, когда и что изменил. Только чтение."""

    list_display = ("action_time", "user", "action_flag", "content_type", "object_repr", "get_change_message")
    list_filter = ("action_flag", ("content_type", admin.RelatedOnlyFieldListFilter), "action_time")
    search_fields = ("object_repr", "change_message", "user__username")
    date_hierarchy = "action_time"
    list_select_related = ("user", "content_type")
    list_per_page = 50

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
