"""Админка магазина: понятная группировка разделов и главная страница с подсказками."""
from django.apps import apps
from django.contrib import admin
from django.urls import reverse
from django.utils.text import capfirst
from django.utils.translation import gettext_lazy as _

# Раздел меню: [(приложение, модель)]. Всё, что здесь не названо, попадает в последний раздел.
SECTIONS = [
    (_("Shop"), "shop", ["catalog.Product", "catalog.Category", "catalog.OptionValue", "catalog.OptionGroup"]),
    (_("Site"), "site", ["core.SiteSettings"]),
    (_("Access and history"), "access", ["admin.LogEntry", "auth.User"]),
]
HIDDEN = {"auth.Group", "axes.AccessLog"}


class ShopAdminSite(admin.AdminSite):
    site_header = site_title = "KE Candles"
    index_title = _("Shop management")

    def get_app_list(self, request, app_label=None):
        original = super().get_app_list(request, app_label)
        if app_label:
            return original
        models = {f"{app['app_label']}.{model['object_name']}": model for app in original for model in app["models"]}
        for key in HIDDEN:
            models.pop(key, None)
        sections = []
        for name, label, keys in SECTIONS:
            found = [models.pop(key) for key in keys if key in models]
            if label == "access":
                found += models.values()
            if found:
                sections.append(
                    {
                        "name": name,
                        "app_label": label,
                        "app_url": reverse("admin:index"),
                        "has_module_perms": True,
                        "models": found,
                    }
                )
        return sections

    def index(self, request, extra_context=None):
        return super().index(request, {**(extra_context or {}), "shop": self._summary(request)})

    def _summary(self, request):
        if not request.user.has_perm("catalog.view_product"):
            return None
        products = apps.get_model("catalog", "Product").objects.all()
        url = reverse("admin:catalog_product_changelist")
        return [
            {"label": _("on site"), "count": products.visible().count(), "url": f"{url}?is_active__exact=1"},
            {"label": _("hidden"), "count": products.filter(is_active=False).count(), "url": f"{url}?is_active__exact=0"},
            {"label": _("sold out"), "count": products.filter(in_stock=False).count(), "url": f"{url}?in_stock__exact=0"},
            {"label": _("without a photo"), "count": products.filter(images=None).count(), "url": f"{url}?photo=no"},
        ]


class PlainTitles:
    """«Товары» вместо «Выберите Товар для изменения»."""

    def changelist_view(self, request, extra_context=None):
        title = capfirst(self.model._meta.verbose_name_plural)
        return super().changelist_view(request, {"title": title, **(extra_context or {})})

    def render_change_form(self, request, context, *args, obj=None, **kwargs):
        name = capfirst(self.model._meta.verbose_name)
        context["title"] = f"{name}: {obj}" if obj else _("%(name)s: new") % {"name": name}
        context["subtitle"] = None
        return super().render_change_form(request, context, *args, obj=obj, **kwargs)
