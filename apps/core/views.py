from django.http import HttpResponse
from django.shortcuts import redirect
from django.views.decorators.http import require_safe


@require_safe
def root_redirect(request):
    """Отправляет на /uz/, /ru/ или /en/ по cookie или языку браузера."""
    response = redirect("catalog:home")
    response["Vary"] = "Accept-Language, Cookie"
    return response


@require_safe
def robots_txt(request):
    # Адрес админки здесь намеренно не указан: robots.txt читают все.
    return HttpResponse("User-agent: *\nDisallow: /*/cart/\n", content_type="text/plain")
