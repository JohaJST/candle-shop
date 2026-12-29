from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.home, name="home"),
    path("candle/<int:pk>/", views.detail, name="detail"),
]
