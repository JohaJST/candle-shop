from io import StringIO

from django.core.management import call_command
from django.db import connection
from django.test.utils import CaptureQueriesContext

from apps.catalog.models import Category, Product
from apps.catalog.text import normalize

from .base import ShopTestCase


class CatalogTests(ShopTestCase):
    def names(self, query):
        response = self.client.get(f"/ru/?{query}")
        self.assertEqual(response.status_code, 200)
        return {product.name_ru for product in response.context["page"]}

    def test_pages_open_in_every_language(self):
        for code, text in (("uz", "Savat"), ("ru", "Корзина"), ("en", "Basket")):
            for path in ("", f"candle/{self.pinecone.pk}/", "cart/"):
                self.assertContains(self.client.get(f"/{code}/{path}"), text)

    def test_dynamic_content_is_translated(self):
        url = f"candle/{self.pinecone.pk}/"
        self.assertContains(self.client.get(f"/en/{url}"), "Winter Pinecone")
        self.assertContains(self.client.get(f"/uz/{url}"), "Qishki qarag‘ay")

    def test_root_uses_browser_language(self):
        response = self.client.get("/", headers={"accept-language": "uz"})
        self.assertRedirects(response, "/uz/")

    def test_language_switch_keeps_page(self):
        response = self.client.post("/i18n/setlang/", {"language": "en", "next": f"/ru/candle/{self.pinecone.pk}/"})
        self.assertRedirects(response, f"/en/candle/{self.pinecone.pk}/")

    def test_search_ignores_case_and_language(self):
        self.assertIn("Алая роза", self.names("q=РОЗА"))
        self.assertIn("Зимняя шишка", self.names("q=pinecone"))
        self.assertIn("Зимняя шишка", self.names("q=qarag'ay"))
        self.assertEqual(self.names("q=трактор"), set())

    def test_search_index_follows_changes(self):
        category = Category.objects.get(slug="mini")
        category.name_ru = "Крохи"
        category.save()
        self.assertEqual(self.names("q=крохи"), {"Мини-свеча"})
        self.assertEqual(normalize("  Ёлка  O‘zbek "), "елка ozbek")

    def test_filters(self):
        self.assertEqual(self.names("category=shaped"), {"Зимняя шишка", "Bubble Candle"})
        self.assertEqual(self.names("max=100000"), {"Мини-свеча"})
        self.assertEqual(self.names("min=300000"), {"Подарочный бокс"})

    def test_options_are_or_inside_group_and_and_between(self):
        scarlet = self.value(Product.objects.get(name_ru="Алая роза"), "Алый").pk
        milk = self.value(self.pinecone, "Молочный").pk
        golden = self.value(Product.objects.get(name_ru="Золотой венок"), "Золотистые цветы").pk
        self.assertEqual(self.names(f"option={scarlet}&option={milk}"), {"Алая роза", "Зимняя шишка", "Bubble Candle"})
        self.assertEqual(self.names(f"option={scarlet}&option={golden}"), set())

    def test_sorting(self):
        page = self.client.get("/ru/?sort=cheap").context["page"]
        prices = [product.price for product in page]
        self.assertEqual(prices, sorted(prices))

    def test_garbage_parameters_do_not_break_page(self):
        for query in ("min=abc&max=-5", "option=x&option=99999999999999999999", "sort=;drop", "page=zzz", "page=-1", "q=%00", "category=%00", "min=²", "q=%27%20OR%201=1--"):
            self.assertEqual(self.client.get(f"/ru/?{query}").status_code, 200, query)

    def test_hidden_products_are_not_reachable(self):
        Product.objects.filter(pk=self.pinecone.pk).update(is_active=False)
        self.assertEqual(self.client.get(f"/ru/candle/{self.pinecone.pk}/").status_code, 404)
        Category.objects.filter(slug="mini").update(is_active=False)
        self.assertEqual(self.client.get(f"/ru/candle/{self.mini.pk}/").status_code, 404)

    def test_fetch_returns_only_results(self):
        response = self.client.get("/ru/", headers={"x-requested-with": "fetch"})
        self.assertNotContains(response, "<html")
        self.assertIn("X-Requested-With", response["Vary"])

    def test_query_count_does_not_grow_with_catalogue(self):
        def count():
            with CaptureQueriesContext(connection) as queries:
                self.client.get("/ru/")
            return len(queries)

        full = count()
        Product.objects.exclude(category__slug__in=["mini", "gift-boxes"]).update(is_active=False)
        self.assertEqual(count(), full)
        self.assertLess(full, 15)


class VariantPhotoTests(ShopTestCase):
    def test_every_colour_flower_decor_and_book_has_a_photo(self):
        for product in Product.objects.prefetch_related("images", "options__value__group"):
            shown = {image.option_id for image in product.images.all()}
            for option in product.options.all():
                if option.value.group.code == "aroma":
                    self.assertTrue(option.value.image, option)
                else:
                    self.assertIn(option.value_id, shown, f"{product}: {option}")

    def test_page_starts_with_photo_and_scent_of_default_options(self):
        response = self.client.get(f"/ru/candle/{self.pinecone.pk}/")
        first = self.pinecone.images.first()
        self.assertEqual(first.option, self.value(self.pinecone, "Пудровый"))
        self.assertContains(response, f'data-slide="0" data-option="{first.option_id}">')
        self.assertContains(response, 'data-scent="cinnamon"')
        self.assertContains(response, f'data-photo="{self.value(self.pinecone, "Роза").image.url}"')

    def test_scent_photos_fill_only_empty_values(self):
        rose, cotton = self.value(self.pinecone, "Роза"), self.value(self.pinecone, "Свежий хлопок")
        kept = cotton.image.name
        type(rose).objects.filter(pk=rose.pk).update(image="")
        call_command("add_scent_photos", stdout=StringIO())
        rose.refresh_from_db()
        cotton.refresh_from_db()
        self.assertTrue(rose.image)
        self.assertEqual(cotton.image.name, kept)

    def test_cart_shows_photo_of_chosen_colour(self):
        milk = self.value(self.pinecone, "Молочный")
        self.add(self.pinecone, **{f"group_{milk.group_id}": milk.pk})
        self.assertContains(self.client.get("/ru/cart/"), self.pinecone.images.get(option=milk).image.url)
