"""Обновляет поисковый индекс и удаляет файлы удалённых фото."""
from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Category, OptionValue, Product, ProductImage, ProductOption


def refresh_index(products):
    for product in products.select_related("category"):
        Product.objects.filter(pk=product.pk).update(search_index=product.build_search_index())


@receiver(post_save, sender=Category)
def category_saved(instance, raw=False, **kwargs):
    if not raw:
        refresh_index(Product.objects.filter(category=instance))


@receiver(post_save, sender=OptionValue)
def option_value_saved(instance, raw=False, **kwargs):
    if not raw:
        refresh_index(Product.objects.filter(options__value=instance))


@receiver([post_save, post_delete], sender=ProductOption)
def product_option_changed(instance, raw=False, **kwargs):
    if not raw:
        refresh_index(Product.objects.filter(pk=instance.product_id))


@receiver(post_delete, sender=OptionValue)
@receiver(post_delete, sender=ProductImage)
def image_deleted(instance, **kwargs):
    if instance.image:
        storage, name = instance.image.storage, instance.image.name
        transaction.on_commit(lambda: storage.delete(name))
