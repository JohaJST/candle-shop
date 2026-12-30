from django import forms
from django.contrib import admin, messages
from django.db.models import Count
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.utils.translation import ngettext
from import_export.admin import ImportExportModelAdmin
from modeltranslation.admin import TranslationAdmin

from apps.core.admin import language_fieldsets
from apps.core.site import PlainTitles

from .models import Category, OptionGroup, OptionValue, Product, ProductImage, ProductOption
from .resources import CategoryResource, OptionValueResource, ProductResource
from .text import normalize


def grouped_options():
    """[(вид, [(id, название)])] — чтобы в списках не повторялось «Аромат: …»."""
    groups = {}
    for value in OptionValue.objects.select_related("group"):
        groups.setdefault(value.group.name, []).append((value.pk, value.name))
    return list(groups.items())


class ProductForm(forms.ModelForm):
    option_set = forms.ModelMultipleChoiceField(
        OptionValue.objects.all(),
        required=False,
        label=_("What can be chosen"),
        help_text=_("Tick everything this candle comes in. Set surcharges below after saving."),
        widget=forms.CheckboxSelectMultiple,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["option_set"].choices = grouped_options()
        if self.instance.pk:
            self.initial["option_set"] = list(self.instance.options.values_list("value_id", flat=True))


class ProductImageInline(admin.StackedInline):
    model = ProductImage
    extra = 0
    fields = ("preview", "image", "option", ("wick_x", "wick_y"), "order")
    readonly_fields = ("preview",)
    classes = ("ke-photos",)

    @admin.display(description=_("Flame"))
    def preview(self, obj):
        # admin.js ставит точку пламени по нажатию на фото и показывает новое фото до сохранения.
        return format_html(
            '<div class="ke-wick" data-wick><div class="ke-wick__photo">{}<i hidden></i></div>'
            '<p>{}</p><button type="button" class="button" data-wick-clear>{}</button></div>',
            format_html('<img src="{}" alt="">', obj.image.url) if obj and obj.image else "",
            _("Click the tip of the wick: the flame will burn there."),
            _("No flame on this photo"),
        )

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        field = super().formfield_for_foreignkey(db_field, request, **kwargs)
        if db_field.name == "option":
            field.choices = [("", _("Any option")), *grouped_options()]
        return field

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        hide_related_buttons(formset.form.base_fields["option"])
        return formset


class ProductOptionInline(admin.TabularInline):
    """Доплаты. Сами варианты отмечаются галочками выше."""

    model = ProductOption
    extra = 0
    fields = ("extra_price", "is_default")
    can_delete = False
    verbose_name_plural = _("Surcharges and default choice")

    def has_add_permission(self, request, obj=None):
        return False


def hide_related_buttons(field):
    for name in ("can_add_related", "can_change_related", "can_delete_related", "can_view_related"):
        setattr(field.widget, name, False)


class HasPhotoFilter(admin.SimpleListFilter):
    title = _("Photo")
    parameter_name = "photo"

    def lookups(self, request, model_admin):
        return [("yes", _("With a photo")), ("no", _("Without a photo"))]

    def queryset(self, request, queryset):
        if self.value() == "yes":
            return queryset.exclude(images=None)
        return queryset.filter(images=None) if self.value() == "no" else queryset


@admin.register(Product)
class ProductAdmin(PlainTitles, ImportExportModelAdmin, TranslationAdmin):
    resource_classes = [ProductResource]
    form = ProductForm
    inlines = [ProductImageInline, ProductOptionInline]
    list_display = ("thumb", "name", "category", "price", "is_active", "in_stock", "is_new", "order")
    list_display_links = ("thumb", "name")
    list_editable = ("price", "is_active", "in_stock", "is_new", "order")
    list_filter = ("category", "is_active", "in_stock", "is_new", HasPhotoFilter)
    search_fields = ("search_index",)
    search_help_text = _("Name, description, category or option in any language")
    list_select_related = ("category",)
    list_per_page = 30
    readonly_fields = ("created_at", "updated_at")
    actions = ("show_on_site", "hide_from_site")
    save_on_top = True
    fieldsets = (
        (_("Main"), {"fields": ("category", "price", ("is_active", "in_stock", "is_new"))}),
        *language_fieldsets("name", "summary", "description"),
        (_("Options"), {"fields": ("option_set",)}),
        (_("Extra"), {"fields": (("volume_ml", "burn_hours"), "order", ("created_at", "updated_at")), "classes": ("collapse",)}),
    )

    def get_inlines(self, request, obj):
        return self.inlines if obj else [ProductImageInline]

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        if "option_set" not in form.changed_data:
            return
        product, chosen = form.instance, form.cleaned_data["option_set"]
        product.options.exclude(value__in=chosen).delete()
        existing = set(product.options.values_list("value_id", flat=True))
        for value in chosen:
            if value.pk not in existing:
                ProductOption.objects.create(product=product, value=value)

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("images")

    def get_search_results(self, request, queryset, search_term):
        # Индекс хранится нормализованным: SQLite не сводит регистр кириллицы.
        return super().get_search_results(request, queryset, normalize(search_term))

    @admin.display(description=_("Photo"))
    def thumb(self, obj):
        return format_html('<img src="{}" class="ke-thumb" alt="">', obj.cover.image.url) if obj.cover else "—"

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
class CategoryAdmin(PlainTitles, ImportExportModelAdmin, TranslationAdmin):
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
class OptionGroupAdmin(PlainTitles, TranslationAdmin):
    list_display = ("name", "code", "display", "is_filter", "order")
    list_editable = ("is_filter", "order")
    search_fields = ("name_ru", "name_uz", "name_en", "code")
    fieldsets = ((None, {"fields": ("code", "display", "is_filter", "order")}), *language_fieldsets("name"))


@admin.register(OptionValue)
class OptionValueAdmin(PlainTitles, ImportExportModelAdmin, TranslationAdmin):
    resource_classes = [OptionValueResource]
    list_display = ("photo", "name", "group", "swatch", "order")
    list_display_links = ("photo", "name")
    list_editable = ("order",)
    list_filter = ("group",)
    list_select_related = ("group",)
    search_fields = ("name_ru", "name_uz", "name_en", "group__name_ru")
    fieldsets = ((None, {"fields": ("group", "photo", "image", "color", "scene", "order")}), *language_fieldsets("name", "note"))
    readonly_fields = ("photo",)

    @admin.display(description=_("Preview"))
    def photo(self, obj):
        return format_html('<img src="{}" class="ke-round" alt="">', obj.image.url) if obj and obj.image else "—"

    @admin.display(description=_("Colour"))
    def swatch(self, obj):
        # Атрибут fill, а не style: inline-стили запрещены CSP.
        if not obj.color:
            return "—"
        return format_html('<svg width="20" height="20"><circle cx="10" cy="10" r="9" fill="{}"/></svg>', obj.color)
