from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.catalog.demo import content
from apps.catalog.models import Category, OptionGroup, OptionValue, Product, ProductImage, ProductOption
from apps.core.models import SiteSettings

IMAGES = Path(content.__file__).parent / "images"


def translate(field, texts):
    ru, uz, en = texts or ("", "", "")
    return {f"{field}_ru": ru, f"{field}_uz": uz, f"{field}_en": en}


def add_scent_photo(value):
    with open(IMAGES / "scents" / f"{value.scene}.webp", "rb") as source:
        value.image = File(source, name=f"{value.scene}.webp")
        value.save()


class Command(BaseCommand):
    help = "Заполняет пустую базу демо-каталогом KE Candles"

    @transaction.atomic
    def handle(self, *args, **options):
        if Product.objects.exists() or Category.objects.exists():
            raise CommandError("В базе уже есть каталог. Команда работает только с пустой базой.")

        self._site()
        categories = {
            slug: Category.objects.create(slug=slug, order=order, **translate("name", name))
            for order, (slug, name) in enumerate(content.CATEGORIES.items())
        }
        values = self._options()
        for order, data in enumerate(content.PRODUCTS):
            self._product(order, data, categories, values)
        self.stdout.write(self.style.SUCCESS(f"Готово: {len(content.PRODUCTS)} товаров"))

    def _site(self):
        fields = {}
        for name, value in content.SITE.items():
            fields |= translate(name, value) if isinstance(value, tuple) else {name: value}
        SiteSettings.objects.update_or_create(pk=1, defaults=fields)

    def _options(self):
        values = {}
        for order, (code, (name, display, is_filter, items)) in enumerate(content.GROUPS.items()):
            group = OptionGroup.objects.create(
                code=code, display=display, is_filter=is_filter, order=order, **translate("name", name)
            )
            for position, (key, (label, note, color)) in enumerate(items.items()):
                value = values[code, key] = OptionValue.objects.create(
                    group=group,
                    color=color,
                    scene=key if code == "aroma" else "",
                    order=position,
                    **translate("name", label),
                    **translate("note", note),
                )
                if code == "aroma":
                    add_scent_photo(value)
        return values

    def _product(self, order, data, categories, values):
        product = Product.objects.create(
            category=categories[data["category"]],
            price=data["price"],
            volume_ml=data.get("volume_ml"),
            is_new=data.get("is_new", False),
            order=order,
            **translate("name", data["name"]),
            **translate("summary", data["summary"]),
            **translate("description", data["description"]),
        )
        for group, key, extra, default in data["options"]:
            ProductOption.objects.create(
                product=product, value=values[group, key], extra_price=extra, is_default=default
            )
        for position, (name, x, y, option) in enumerate(data["images"]):
            with open(IMAGES / f"{name}.webp", "rb") as source:
                ProductImage.objects.create(
                    product=product,
                    image=File(source, name=f"{name}.webp"),
                    option=values[tuple(option.split(":"))] if option else None,
                    wick_x=x,
                    wick_y=y,
                    order=position,
                )
