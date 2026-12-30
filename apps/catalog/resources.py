"""Колонки файлов импорта и экспорта."""
from import_export import fields, resources
from import_export.widgets import ForeignKeyWidget

from .models import LANGUAGE_CODES, Category, OptionGroup, OptionValue, Product


def translated(*names):
    return [f"{name}_{code}" for name in names for code in LANGUAGE_CODES]


class CategoryResource(resources.ModelResource):
    class Meta:
        model = Category
        import_id_fields = ["slug"]
        fields = ["slug", *translated("name"), "order", "is_active"]
        skip_unchanged = True


class OptionValueResource(resources.ModelResource):
    group = fields.Field("group", "group", ForeignKeyWidget(OptionGroup, "code"))

    class Meta:
        model = OptionValue
        fields = ["id", "group", *translated("name", "note"), "color", "scene", "order"]
        skip_unchanged = True
        clean_model_instances = True


class ProductResource(resources.ModelResource):
    category = fields.Field("category", "category", ForeignKeyWidget(Category, "slug"))

    class Meta:
        model = Product
        fields = [
            "id",
            "category",
            *translated("name", "summary", "description"),
            "price",
            "volume_ml",
            "burn_hours",
            "is_new",
            "in_stock",
            "is_active",
            "order",
        ]
        skip_unchanged = True
        clean_model_instances = True
