from django.contrib.admin.apps import AdminConfig


class ShopAdminConfig(AdminConfig):
    """Подключает нашу админку вместо стандартной."""

    default_site = "apps.core.site.ShopAdminSite"
