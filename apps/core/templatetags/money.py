from django import template
from django.utils.translation import gettext as _

register = template.Library()


def format_price(value):
    amount = f"{int(value):,}".replace(",", "\u00a0")
    return _("%(amount)s sum") % {"amount": amount}


@register.filter
def price(value):
    return format_price(value)
