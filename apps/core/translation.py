from modeltranslation.translator import TranslationOptions, register

from .models import SiteSettings


@register(SiteSettings)
class SiteSettingsTranslation(TranslationOptions):
    fields = ("hero_title", "hero_text", "about_title", "about_text", "delivery_text", "care_text", "city")
