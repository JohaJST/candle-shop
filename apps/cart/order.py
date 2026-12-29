"""Готовый текст заказа для Telegram."""
from urllib.parse import quote

from django.utils.translation import gettext as _

from apps.core.templatetags.money import format_price

# Более длинные ссылки Telegram может не открыть: тогда текст копируют кнопкой.
MAX_URL_LENGTH = 4000


def order_text(cart):
    rows = [_("Hello! I would like to order:"), ""]
    for number, line in enumerate(cart.lines, 1):
        rows.append(f"{number}. {line.product.name} × {line.quantity} — {format_price(line.total)}")
        rows += [f"   {option.value.group.name}: {option.value.name}" for option in line.options]
    rows += ["", _("Total: %(total)s") % {"total": format_price(cart.total)}]
    return "\n".join(rows)


def order_url(username, text):
    base = f"https://t.me/{username}"
    url = f"{base}?text={quote(text)}"
    return url if len(url) <= MAX_URL_LENGTH else base
