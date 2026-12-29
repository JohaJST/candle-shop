from django.contrib import admin, messages
from django.db.models import Count
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext
from import_export.admin import ImportExportModelAdmin
from modeltranslation.admin import TranslationAdmin

from apps.core.admin import language_fieldsets
from apps.core.templatetags.money import format_price

from .models import Category, OptionGroup, OptionValue, Product, ProductImage, ProductOption
from .resources import CategoryResource, OptionValueResource, ProductResource
from .text import normalize


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 0
    fields = ("preview", "image", "option", "wick_x", "wick_y", "order")
    readonly_fields = ("preview",)
    autocomplete_fields = ("option",)

    @admin.display(description=_("Preview"))
    def preview(self, obj):
        return format_html('<img src="{}" class="ke-thumb" alt="">', obj.image.url) if obj.image else "—"


class ProductOptionInline(admin.TabularInline):
    model = ProductOption
    extra = 0
    autocomplete_fields = ("value",)


@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin, TranslationAdmin):
    resource_classes = [ProductResource]
    inlines = [ProductImageInline, ProductOptionInline]
    list_display = ("thumb", "name", "category", "price_display", "in_stock", "is_new", "is_active", "order", "updated_at")
    list_display_links = ("thumb", "name")
    list_editable = ("in_stock", "is_new", "is_active", "order")
    list_filter = ("category", "is_active", "in_stock", "is_new", ("options__value", admin.RelatedOnlyFieldListFilter), "created_at")
    search_fields = ("search_index",)
    search_help_text = _("Name, description, category or option in any language")
    list_select_related = ("category",)
    list_per_page = 30
    date_hierarchy = "created_at"
    autocomplete_fields = ("category",)
    readonly_fields = ("created_at", "updated_at")
    actions = ("show_on_site", "hide_from_site")
    save_on_top = True
    fieldsets = (
        (None, {"fields": ("category", "price", ("volume_ml", "burn_hours"), ("is_active", "in_stock", "is_new"), "order")}),
        *language_fieldsets("name", "summary", "description"),
        (_("Dates"), {"fields": (("created_at", "updated_at"),), "classes": ("collapse",)}),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("images")

    def get_search_results(self, request, queryset, search_term):
        # Индекс хранится нормализованным: SQLite не сводит регистр кириллицы.
        return super().get_search_results(request, queryset, normalize(search_term))

    @admin.display(description=_("Photo"))
    def thumb(self, obj):
        return format_html('<img src="{}" class="ke-thumb" alt="">', obj.cover.image.url) if obj.cover else "—"

    @admin.display(description=_("Price"), ordering="price")
    def price_display(self, obj):
        return format_price(obj.price)

    def _set_active(self, request, queryset, value):
        # Сохраняем по одному, чтобы каждое изменение попало в журнал.
        count = 0
        for product in queryset.select_related("category"):
            product.is_active = value
            product.save()
            self.log_change(request, product, [{"changed": {"fields": ["is_active"]}}])
            count += 1
        text = ngettext("%(count)d product updated.", "%(count)d products updated.", count)
        self.message_user(request, text % {"count": count}, messages.SUCCESS)

    @admin.action(description=_("Show on site"), permissions=["change"])
    def show_on_site(self, request, queryset):
        self._set_active(request, queryset, True)

    @admin.action(description=_("Hide from site"), permissions=["change"])
    def hide_from_site(self, request, queryset):
        self._set_active(request, queryset, False)


@admin.register(Category)
class CategoryAdmin(ImportExportModelAdmin, TranslationAdmin):
    resource_classes = [CategoryResource]
    list_display = ("name", "slug", "product_count", "is_active", "order")
    list_editable = ("is_active", "order")
    list_filter = ("is_active",)
    search_fields = ("name_ru", "name_uz", "name_en", "slug")
    fieldsets = ((None, {"fields": ("slug", "is_active", "order")}), *language_fieldsets("name"))

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_products=Count("products"))

    @admin.display(description=_("Products"), ordering="_products")
    def product_count(self, obj):
        return obj._products


@admin.register(OptionGroup)
class OptionGroupAdmin(TranslationAdmin):
    list_display = ("name", "code", "display", "is_filter", "order")
    list_editable = ("is_filter", "order")
    search_fields = ("name_ru", "name_uz", "name_en", "code")
    fieldsets = ((None, {"fields": ("code", "display", "is_filter", "order")}), *language_fieldsets("name"))


@admin.register(OptionValue)
class OptionValueAdmin(ImportExportModelAdmin, TranslationAdmin):
    resource_classes = [OptionValueResource]
    list_display = ("name", "group", "swatch", "order")
    list_editable = ("order",)
    list_filter = ("group",)
    list_select_related = ("group",)
    search_fields = ("name_ru", "name_uz", "name_en", "group__name_ru")
    fieldsets = ((None, {"fields": ("group", "color", "order")}), *language_fieldsets("name", "note"))

    @admin.display(description=_("Colour"))
    def swatch(self, obj):
        # Атрибут fill, а не style: inline-стили запрещены CSP.
        if not obj.color:
            return "—"
        return format_html('<svg width="20" height="20"><circle cx="10" cy="10" r="9" fill="{}"/></svg>', obj.color)
