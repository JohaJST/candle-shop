from modeltranslation.translator import TranslationOptions, register

from .models import Category, OptionGroup, OptionValue, Product


@register(Category)
class CategoryTranslation(TranslationOptions):
    fields = ("name",)


@register(OptionGroup)
class OptionGroupTranslation(TranslationOptions):
    fields = ("name",)


@register(OptionValue)
class OptionValueTranslation(TranslationOptions):
    fields = ("name", "note")


@register(Product)
class ProductTranslation(TranslationOptions):
    fields = ("name", "summary", "description")
