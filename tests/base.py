import tempfile
from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings

from apps.catalog.models import Product

MEDIA = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)


@override_settings(MEDIA_ROOT=MEDIA.name)
class ShopTestCase(TestCase):
    """База с демо-каталогом."""

    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())
        cls.pinecone = Product.objects.get(name_ru="Зимняя шишка")
        cls.mini = Product.objects.get(name_ru="Мини-свеча")

    def add(self, product, quantity=1, **extra):
        return self.client.post(f"/ru/cart/add/{product.pk}/", {"quantity": quantity, **extra})

    def value(self, product, name):
        return product.options.get(value__name_ru=name).value
