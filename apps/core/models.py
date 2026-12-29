from django.core.validators import RegexValidator, URLValidator
from django.db import models
from django.utils.translation import gettext_lazy as _


class SiteSettings(models.Model):
    """Единственная запись с текстами и контактами сайта."""

    hero_title = models.CharField(_("Greeting title"), max_length=120)
    hero_text = models.TextField(_("Greeting text"), max_length=400)
    about_title = models.CharField(_("About title"), max_length=120)
    about_text = models.TextField(_("About text"))
    delivery_text = models.TextField(_("Delivery terms"))
    care_text = models.TextField(_("Candle care"), blank=True)
    city = models.CharField(_("City"), max_length=80)
    telegram_channel = models.URLField(_("Telegram channel"), validators=[URLValidator(schemes=["https"])])
    order_username = models.CharField(
        _("Telegram username for orders"),
        max_length=32,
        validators=[RegexValidator(r"^[A-Za-z0-9_]{5,32}$")],
        help_text=_("Without @"),
    )
    show_snow = models.BooleanField(_("Falling snow"), default=True)

    class Meta:
        verbose_name = _("Site settings")
        verbose_name_plural = _("Site settings")

    def __str__(self):
        return "KE Candles"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        return cls.objects.filter(pk=1).first() or cls(
            pk=1,
            hero_title="KE Candles",
            telegram_channel="https://t.me/kecandels_tashkent",
            order_username="khamraeva_e",
        )
