from django.conf import settings
from django.urls import translate_url
from django.utils.functional import SimpleLazyObject

from .models import SiteSettings

THEMES = {"light", "dark"}


def site(request):
    theme = request.COOKIES.get("theme")
    return {
        "site": SimpleLazyObject(SiteSettings.load),
        "theme": theme if theme in THEMES else "",
        "snow_off": request.COOKIES.get("snow") == "off",
        "alternates": SimpleLazyObject(lambda: _alternates(request)),
    }


def _alternates(request):
    """Адреса текущей страницы на всех языках (для hreflang)."""
    url = request.build_absolute_uri(request.path)
    return [(code, translate_url(url, code)) for code, _name in settings.LANGUAGES]
