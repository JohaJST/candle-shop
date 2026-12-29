from django.conf import settings
from django.core import signing

from apps.cart.cart import SALT
from apps.catalog.models import Product

from .base import ShopTestCase


class CartTests(ShopTestCase):
    def lines(self):
        return self.client.get("/ru/cart/").context["cart"].lines

    def test_add_and_merge_same_choice(self):
        self.add(self.pinecone, 2)
        self.add(self.pinecone)
        (line,) = self.lines()
        self.assertEqual((line.quantity, line.total), (3, 450_000))

    def test_different_options_are_separate_lines(self):
        plain, yellow = self.value(self.mini, "Без декора"), self.value(self.mini, "Жёлтый")
        for value in (plain, yellow):
            self.add(self.mini, **{f"group_{value.group_id}": value.pk})
        self.assertEqual(sorted(line.unit_price for line in self.lines()), [35_000, 45_000])

    def test_foreign_option_is_replaced_with_default(self):
        foreign = self.value(self.mini, "Без декора")
        self.add(self.pinecone, group_1=foreign.pk, group_x="abc")
        (line,) = self.lines()
        self.assertNotIn(foreign.pk, [option.value_id for option in line.options])
        self.assertEqual(len(line.options), 2)

    def test_price_from_client_is_ignored(self):
        self.add(self.pinecone, price=1, total=1)
        self.assertEqual(self.lines()[0].total, 150_000)

    def test_quantity_limits(self):
        self.add(self.pinecone, 999)
        self.assertEqual(self.lines()[0].quantity, settings.CART_MAX_QUANTITY)
        self.add(self.mini, -5)
        self.assertEqual(self.lines()[1].quantity, 1)

    def test_update_and_remove(self):
        self.add(self.pinecone)
        key = self.lines()[0].key
        response = self.client.post("/ru/cart/update/", {"key": key, "quantity": 4}, headers={"x-requested-with": "fetch"})
        self.assertEqual(response.json()["count"], 4)
        self.client.post("/ru/cart/update/", {"key": key, "quantity": 0})
        self.assertEqual(self.lines(), [])
        self.assertEqual(self.client.cookies[settings.CART_COOKIE_NAME].value, "")

    def test_tampered_cookie_gives_empty_cart(self):
        self.add(self.pinecone)
        good = self.client.cookies[settings.CART_COOKIE_NAME].value
        for bad in (good[:-2] + "xx", "garbage", signing.dumps([[1, [], 1]], salt="other"), signing.dumps("text", salt=SALT)):
            self.client.cookies[settings.CART_COOKIE_NAME] = bad
            self.assertEqual(self.lines(), [])

    def test_line_limit_and_cookie_size(self):
        aromas = [option.value for option in self.pinecone.options.filter(value__group__code="aroma")]
        colors = [option.value for option in self.pinecone.options.filter(value__group__code="color")]
        bubble = Product.objects.get(name_ru="Bubble Candle")
        for product in (self.pinecone, bubble):
            for aroma in aromas:
                for color in colors:
                    response = self.add(product, 20, **{f"group_{aroma.group_id}": aroma.pk, f"group_{color.group_id}": color.pk})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(self.lines()), settings.CART_MAX_LINES)
        self.assertLess(len(self.client.cookies[settings.CART_COOKIE_NAME].value), 3500)

    def test_unavailable_product_leaves_cart(self):
        self.add(self.pinecone)
        Product.objects.filter(pk=self.pinecone.pk).update(in_stock=False)
        self.assertEqual(self.lines(), [])
        self.assertEqual(self.add(self.pinecone).status_code, 404)

    def test_order_link_goes_to_seller(self):
        self.add(self.pinecone, 2)
        context = self.client.get("/ru/cart/").context
        self.assertTrue(context["order_url"].startswith("https://t.me/khamraeva_e?text="))
        self.assertIn("Зимняя шишка × 2", context["order_text"])
        self.assertIn("300\u00a0000 сум", context["order_text"])
