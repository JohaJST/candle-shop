from django.conf import settings
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render
from django.utils.cache import patch_vary_headers
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_safe

from . import selectors
from .models import Product

SORT_LABELS = {
    "popular": _("Our choice"),
    "new": _("Newest"),
    "cheap": _("Price: low to high"),
    "expensive": _("Price: high to low"),
}


@require_safe
def home(request):
    """Главная с каталогом. На запрос из JS отдаёт только список товаров."""
    filters = selectors.CatalogFilter.from_query(request.GET)
    paginator = Paginator(selectors.filter_products(filters), settings.CATALOG_PAGE_SIZE)
    context = {"filters": filters, "page": paginator.get_page(request.GET.get("page"))}

    if request.headers.get("X-Requested-With") == "fetch":
        template = "catalog/_results.html"
    else:
        template = "catalog/home.html"
        context |= {
            "categories": selectors.active_categories(),
            "filter_groups": selectors.filter_groups(),
            "sort_labels": SORT_LABELS.items(),
            "gift": Product.objects.visible().filter(category__slug="gift-boxes").with_details().first(),
        }
    response = render(request, template, context)
    patch_vary_headers(response, ["X-Requested-With"])
    return response


@require_safe
def detail(request, pk):
    product = get_object_or_404(Product.objects.visible().with_details(), pk=pk)
    return render(
        request,
        "catalog/detail.html",
        {
            "product": product,
            "related": selectors.related_products(product),
            "max_quantity": settings.CART_MAX_QUANTITY,
        },
    )
