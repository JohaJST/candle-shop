from django.utils.functional import SimpleLazyObject

from .cart import Cart


def cart(request):
    return {"cart_count": SimpleLazyObject(lambda: len(Cart(request)))}
