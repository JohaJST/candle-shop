"""Настоящий IP посетителя для защиты от подбора пароля."""
from ipaddress import ip_address

from django.conf import settings


def client_ip(request):
    """Берёт адрес, который дописал наш прокси.

    Всё левее в X-Forwarded-For посетитель может прислать сам, поэтому считаем справа.
    """
    chain = [part.strip() for part in request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")]
    count = settings.PROXY_COUNT
    if count and len(chain) >= count:
        try:
            return str(ip_address(chain[-count]))
        except ValueError:
            pass
    return request.META.get("REMOTE_ADDR")
