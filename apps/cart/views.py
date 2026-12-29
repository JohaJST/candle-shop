from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from apps.catalog.models import Product
from apps.core.models import SiteSettings

from .cart import Cart, CartFull
from .order import order_text, order_url


def _is_fetch(request):
    return request.headers.get("X-Requested-With") == "fetch"


def _int(value, default=1):
    value = (value or "").strip()
    return int(value) if value.isascii() and value.isdigit() and len(value) <= 9 else default


def _cart_context(cart):
    text = order_text(cart)
    return {"cart": cart, "order_text": text, "order_url": order_url(SiteSettings.load().order_username, text)}


@never_cache
@require_safe
def show(request):
    cart = Cart(request)
    response = render(request, "cart/cart.html", _cart_context(cart) | {"cart_count": len(cart)})
    return cart.save(response)


@require_POST
def add(request, pk):
    product = get_object_or_404(Product.objects.visible().filter(in_stock=True).with_details(), pk=pk)
    chosen = {_int(value, 0) for name, value in request.POST.items() if name.startswith("group_")}
    cart = Cart(request)
    try:
        cart.add(product, chosen, max(1, _int(request.POST.get("quantity"))))
    except CartFull:
        if _is_fetch(request):
            return JsonResponse({"message": _("The basket is full. Remove something first.")}, status=409)
        return redirect("cart:show")

    if _is_fetch(request):
        response = JsonResponse({"count": len(cart), "message": _("Added to basket")})
    else:
        response = redirect("cart:show")
    return cart.save(response)


@require_POST
def update(request):
    cart = Cart(request)
    cart.set_quantity(request.POST.get("key", "")[:200], _int(request.POST.get("quantity")))
    if _is_fetch(request):
        html = render_to_string("cart/_contents.html", _cart_context(cart), request)
        response = JsonResponse({"count": len(cart), "html": html})
    else:
        response = redirect("cart:show")
    return cart.save(response)
