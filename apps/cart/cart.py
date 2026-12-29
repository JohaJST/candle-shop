"""Корзина в подписанной cookie.

В cookie лежит только [[id товара, [id опций], количество], …].
Названия и цены всегда берутся из базы, поэтому подменить цену нельзя.
"""
from dataclasses import dataclass
from functools import cached_property

from django.conf import settings
from django.core import signing

from apps.catalog.models import Product

SALT = "apps.cart"


class CartFull(Exception):
    """Достигнут лимит разных позиций."""


@dataclass
class Line:
    key: str
    product: Product
    options: list
    quantity: int

    @property
    def unit_price(self):
        return self.product.price + sum(option.extra_price for option in self.options)

    @property
    def total(self):
        return self.unit_price * self.quantity

    @property
    def image(self):
        """Фото выбранного варианта, если оно есть."""
        chosen = {option.value_id for option in self.options}
        images = self.product.images.all()
        return next((image for image in images if image.option_id in chosen), self.product.cover)


def make_key(product_id, option_ids):
    return "-".join(map(str, [product_id, *sorted(option_ids)]))


def clamp(quantity):
    return max(1, min(quantity, settings.CART_MAX_QUANTITY))


class Cart:
    def __init__(self, request):
        self.items = self._read(request.COOKIES.get(settings.CART_COOKIE_NAME))

    @staticmethod
    def _read(raw):
        """{ключ: (id товара, id опций, количество)}. Испорченная cookie — пустая корзина."""
        if not raw:
            return {}
        try:
            data = signing.loads(raw, salt=SALT, max_age=settings.CART_COOKIE_AGE)
            return {make_key(pk, options): (pk, options, clamp(qty)) for pk, options, qty in data}
        except (signing.BadSignature, ValueError, TypeError):
            return {}

    def add(self, product, option_values, quantity=1):
        """option_values — id выбранных OptionValue. Чужие отбрасываются, недостающие берутся по умолчанию."""
        chosen = []
        for entry in product.option_groups:
            option = next((o for o in entry["options"] if o.value_id in option_values), entry["selected"])
            chosen.append(option.value_id)
        key = make_key(product.pk, chosen)
        current = self.items.get(key)
        if current is None and len(self.items) >= settings.CART_MAX_LINES:
            raise CartFull
        self.items[key] = (product.pk, sorted(chosen), clamp(quantity + (current[2] if current else 0)))
        self.__dict__.pop("lines", None)

    def set_quantity(self, key, quantity):
        """0 и меньше удаляет позицию."""
        if key not in self.items:
            return
        if quantity <= 0:
            del self.items[key]
        else:
            pk, options, _old = self.items[key]
            self.items[key] = (pk, options, clamp(quantity))
        self.__dict__.pop("lines", None)

    @cached_property
    def lines(self):
        """Позиции с данными из базы. Снятые с продажи товары и опции удаляются."""
        ids = {pk for pk, _options, _qty in self.items.values()}
        products = Product.objects.visible().filter(in_stock=True).with_details().in_bulk(ids)
        lines = []
        for key, (pk, option_ids, quantity) in list(self.items.items()):
            product = products.get(pk)
            options = [o for o in product.options.all() if o.value_id in option_ids] if product else []
            if product is None or len(options) != len(option_ids) or len(options) != len(product.option_groups):
                del self.items[key]
                continue
            lines.append(Line(key, product, options, quantity))
        return lines

    @property
    def total(self):
        return sum(line.total for line in self.lines)

    def __len__(self):
        return sum(quantity for _pk, _options, quantity in self.items.values())

    def save(self, response):
        if not self.items:
            response.delete_cookie(settings.CART_COOKIE_NAME, samesite="Lax")
            return response
        value = signing.dumps([list(item) for item in self.items.values()], salt=SALT, compress=True)
        response.set_cookie(
            settings.CART_COOKIE_NAME,
            value,
            max_age=settings.CART_COOKIE_AGE,
            httponly=True,
            samesite="Lax",
            secure=settings.SESSION_COOKIE_SECURE,
        )
        return response
