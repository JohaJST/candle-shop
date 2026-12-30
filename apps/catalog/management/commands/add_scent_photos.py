from django.core.management.base import BaseCommand

from apps.catalog.models import OptionValue, ProductImage

from .seed_demo import add_scent_photo


class Command(BaseCommand):
    help = "Добавляет фото ароматам, у которых его нет. Загруженные вручную фото не трогает."

    def handle(self, *args, **options):
        values = list(OptionValue.objects.filter(image="").exclude(scene=""))
        for value in values:
            add_scent_photo(value)
        # Единственное фото товара с одним цветком привязываем к этому цветку.
        linked = 0
        for photo in ProductImage.objects.filter(option=None).select_related("product"):
            flowers = photo.product.options.filter(value__group__code="flower")
            if photo.product.images.count() == 1 and len(flowers) == 1:
                photo.option = flowers[0].value
                photo.save()
                linked += 1
        self.stdout.write(self.style.SUCCESS(f"Фото ароматов: {len(values)}, привязано к цветку: {linked}"))
