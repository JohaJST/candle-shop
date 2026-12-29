"""Все выборки каталога. Параметры запроса приводятся к типам здесь."""
from collections import defaultdict
from dataclasses import dataclass, field

from django.db.models import Case, IntegerField, Value, When

from .models import Category, OptionValue, Product
from .text import normalize

SORTS = {
    "popular": ("order", "-id"),
    "new": ("-created_at", "-id"),
    "cheap": ("price", "order"),
    "expensive": ("-price", "order"),
}
MAX_QUERY_LENGTH = 80
MAX_WORDS = 6
MAX_PRICE = 100_000_000


def _positive_int(value, maximum=MAX_PRICE):
    """Целое из пользовательского ввода или None."""
    value = (value or "").strip()
    if value.isascii() and value.isdigit() and len(value) <= 12:
        return min(int(value), maximum)
    return None


@dataclass
class CatalogFilter:
    query: str = ""
    category: str = ""
    options: set = field(default_factory=set)
    price_min: int | None = None
    price_max: int | None = None
    sort: str = "popular"

    @classmethod
    def from_query(cls, params):
        options = (_positive_int(value, 2**31) for value in params.getlist("option")[:50])
        sort = params.get("sort", "")
        return cls(
            query=params.get("q", "").replace("\x00", "").strip()[:MAX_QUERY_LENGTH],
            category=params.get("category", "").replace("\x00", "")[:50],
            options={value for value in options if value},
            price_min=_positive_int(params.get("min")),
            price_max=_positive_int(params.get("max")),
            sort=sort if sort in SORTS else "popular",
        )

    @property
    def panel_count(self):
        """Сколько условий задано в панели фильтров."""
        return len(self.options) + (self.price_min is not None) + (self.price_max is not None)

    @property
    def is_active(self):
        return bool(self.query or self.category or self.panel_count)


def filter_products(filters):
    products = Product.objects.visible()
    for word in normalize(filters.query).split()[:MAX_WORDS]:
        products = products.filter(search_index__contains=word)
    if filters.category:
        products = products.filter(category__slug=filters.category)
    if filters.price_min is not None:
        products = products.filter(price__gte=filters.price_min)
    if filters.price_max is not None:
        products = products.filter(price__lte=filters.price_max)

    # Внутри одной группы — «или», между группами — «и».
    by_group = defaultdict(list)
    for pk, group_id in OptionValue.objects.filter(pk__in=filters.options).values_list("pk", "group_id"):
        by_group[group_id].append(pk)
    for values in by_group.values():
        products = products.filter(options__value__in=values)
    if by_group:
        products = products.distinct()

    return products.order_by(*SORTS[filters.sort]).with_details()


def active_categories():
    return Category.objects.filter(is_active=True, products__is_active=True).distinct()


def filter_groups():
    """Опции, которые реально есть у товаров, по группам."""
    values = (
        OptionValue.objects.filter(
            group__is_filter=True,
            product_options__product__is_active=True,
            product_options__product__category__is_active=True,
        )
        .select_related("group")
        .distinct()
    )
    groups = {}
    for value in values:
        groups.setdefault(value.group_id, {"group": value.group, "values": []})["values"].append(value)
    return list(groups.values())


def related_products(product, limit=4):
    """Сначала из той же категории, затем остальные."""
    same = Case(When(category_id=product.category_id, then=Value(0)), default=Value(1), output_field=IntegerField())
    return (
        Product.objects.visible().exclude(pk=product.pk).annotate(rank=same).order_by("rank", "order", "-id").with_details()[:limit]
    )
