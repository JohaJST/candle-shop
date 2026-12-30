from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse
from django.utils.functional import cached_property
from django.utils.translation import gettext_lazy as _

from .images import to_webp, upload_path, validate_image_format, validate_image_size
from .text import normalize

LANGUAGE_CODES = [code for code, _name in settings.LANGUAGES]
PHOTO_VALIDATORS = [
    FileExtensionValidator(["jpg", "jpeg", "png", "webp"]),
    validate_image_size,
    validate_image_format,
]
PERCENT = [MinValueValidator(0), MaxValueValidator(100)]


class Category(models.Model):
    name = models.CharField(_("Name"), max_length=80)
    slug = models.SlugField(_("Slug"), unique=True)
    order = models.PositiveSmallIntegerField(_("Order"), default=0)
    is_active = models.BooleanField(_("Shown on site"), default=True)

    class Meta:
        verbose_name = _("Category")
        verbose_name_plural = _("Categories")
        ordering = ["order", "id"]

    def __str__(self):
        return self.name


class OptionGroup(models.Model):
    """Вид уточнения: аромат, цвет, цветок внутри, декор, книга."""

    class Display(models.TextChoices):
        CHIP = "chip", _("Buttons")
        SWATCH = "swatch", _("Colour circles")

    name = models.CharField(_("Name"), max_length=60)
    code = models.SlugField(_("Code"), unique=True)
    display = models.CharField(_("Display"), max_length=10, choices=Display, default=Display.CHIP)
    is_filter = models.BooleanField(_("Use as catalogue filter"), default=False)
    order = models.PositiveSmallIntegerField(_("Order"), default=0)

    class Meta:
        verbose_name = _("Option type")
        verbose_name_plural = _("Option types")
        ordering = ["order", "id"]

    def __str__(self):
        return self.name


class OptionValue(models.Model):
    class Scene(models.TextChoices):
        """Рисунок, который ложится на фото свечи при выборе аромата."""

        VANILLA = "vanilla", _("Vanilla flower")
        LAVENDER = "lavender", _("Lavender")
        CINNAMON = "cinnamon", _("Orange and cinnamon")
        ROSE = "rose", _("Rose")
        COTTON = "cotton", _("Cotton")

    group = models.ForeignKey(OptionGroup, models.CASCADE, related_name="values", verbose_name=_("Option type"))
    name = models.CharField(_("Name"), max_length=100)
    note = models.CharField(_("Note"), max_length=120, blank=True)
    color = models.CharField(
        _("Colour"), max_length=7, blank=True, validators=[RegexValidator(r"^#[0-9a-fA-F]{6}$")], help_text="#A1B2C3"
    )
    scene = models.CharField(
        _("Drawing on the photo"),
        max_length=12,
        blank=True,
        choices=Scene,
        help_text=_("For scents: appears over the candle photo when the customer picks this option"),
    )
    image = models.ImageField(
        _("Photo"),
        upload_to=upload_path,
        blank=True,
        validators=PHOTO_VALIDATORS,
        help_text=_("Shown on the choice button and in the corner of the candle photo"),
    )
    order = models.PositiveSmallIntegerField(_("Order"), default=0)

    class Meta:
        verbose_name = _("Option")
        verbose_name_plural = _("Options")
        ordering = ["group__order", "group_id", "order", "id"]

    def __str__(self):
        return f"{self.group.name}: {self.name}"

    def save(self, *args, **kwargs):
        if self.image and not self.image._committed:
            self.image = to_webp(self.image)
        super().save(*args, **kwargs)


class ProductQuerySet(models.QuerySet):
    def visible(self):
        return self.filter(is_active=True, category__is_active=True)

    def with_details(self):
        return self.select_related("category").prefetch_related(
            "images",
            models.Prefetch("options", ProductOption.objects.select_related("value__group")),
        )


class Product(models.Model):
    category = models.ForeignKey(Category, models.PROTECT, related_name="products", verbose_name=_("Category"))
    name = models.CharField(_("Name"), max_length=120)
    summary = models.CharField(_("Short description"), max_length=200)
    description = models.TextField(_("Description"))
    price = models.PositiveIntegerField(_("Price, sum"), validators=[MinValueValidator(1)])
    volume_ml = models.PositiveSmallIntegerField(_("Volume, ml"), null=True, blank=True)
    burn_hours = models.PositiveSmallIntegerField(_("Burning time, hours"), null=True, blank=True)
    is_new = models.BooleanField(_("New"), default=False)
    in_stock = models.BooleanField(_("Available to order"), default=True)
    is_active = models.BooleanField(_("Shown on site"), default=True)
    order = models.PositiveSmallIntegerField(_("Order"), default=0)
    created_at = models.DateTimeField(_("Created"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated"), auto_now=True)
    search_index = models.TextField(editable=False, default="")

    objects = ProductQuerySet.as_manager()

    class Meta:
        verbose_name = _("Product")
        verbose_name_plural = _("Products")
        ordering = ["order", "-id"]
        indexes = [models.Index(fields=["is_active", "order"]), models.Index(fields=["price"])]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:detail", args=[self.pk])

    # Свойства ниже читают данные, загруженные через with_details().
    @cached_property
    def cover(self):
        return next(iter(self.images.all()), None)

    @cached_property
    def option_groups(self):
        """[{"group", "options", "selected"}] в порядке показа."""
        groups = {}
        for option in self.options.all():
            entry = groups.setdefault(option.value.group_id, {"group": option.value.group, "options": []})
            entry["options"].append(option)
        for entry in groups.values():
            entry["selected"] = next((o for o in entry["options"] if o.is_default), entry["options"][0])
        return list(groups.values())

    @cached_property
    def selected_scent(self):
        """Вариант с фото или рисунком, выбранный сразу при открытии страницы."""
        return next((g["selected"].value for g in self.option_groups if g["selected"].value.scene or g["selected"].value.image), None)

    @cached_property
    def min_price(self):
        return self.price + sum(min(o.extra_price for o in g["options"]) for g in self.option_groups)

    @cached_property
    def has_price_range(self):
        return any(len({o.extra_price for o in g["options"]}) > 1 for g in self.option_groups)

    @cached_property
    def default_price(self):
        return self.price + sum(g["selected"].extra_price for g in self.option_groups)

    def build_search_index(self):
        parts = [getattr(self, f"{field}_{code}") for field in ("name", "summary", "description") for code in LANGUAGE_CODES]
        parts += [getattr(self.category, f"name_{code}") for code in LANGUAGE_CODES]
        if self.pk:
            for option in self.options.select_related("value"):
                parts += [getattr(option.value, f"name_{code}") for code in LANGUAGE_CODES]
        return normalize(" ".join(part for part in parts if part))

    def save(self, *args, **kwargs):
        self.search_index = self.build_search_index()
        super().save(*args, **kwargs)


class ProductOption(models.Model):
    product = models.ForeignKey(Product, models.CASCADE, related_name="options", verbose_name=_("Product"))
    value = models.ForeignKey(OptionValue, models.PROTECT, related_name="product_options", verbose_name=_("Option"))
    extra_price = models.PositiveIntegerField(_("Extra price, sum"), default=0)
    is_default = models.BooleanField(_("Selected by default"), default=False)

    class Meta:
        verbose_name = _("Product option")
        verbose_name_plural = _("Product options")
        ordering = ["value__group__order", "value__group_id", "value__order", "value_id"]
        constraints = [models.UniqueConstraint(fields=["product", "value"], name="unique_product_option")]

    def __str__(self):
        return str(self.value)


class ProductImage(models.Model):
    product = models.ForeignKey(Product, models.CASCADE, related_name="images", verbose_name=_("Product"))
    image = models.ImageField(
        _("Photo"),
        upload_to=upload_path,
        width_field="width",
        height_field="height",
        validators=PHOTO_VALIDATORS,
    )
    width = models.PositiveIntegerField(editable=False, default=0)
    height = models.PositiveIntegerField(editable=False, default=0)
    option = models.ForeignKey(
        OptionValue,
        models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("Show for option"),
        help_text=_("The photo opens when the customer picks this option"),
    )
    wick_x = models.FloatField(
        _("Wick, % from left"), null=True, blank=True, validators=PERCENT, help_text=_("Where the flame burns on the photo")
    )
    wick_y = models.FloatField(_("Wick, % from top"), null=True, blank=True, validators=PERCENT)
    order = models.PositiveSmallIntegerField(_("Order"), default=0)

    class Meta:
        verbose_name = _("Photo")
        verbose_name_plural = _("Photos")
        ordering = ["order", "id"]

    def __str__(self):
        return f"#{self.pk}"

    @property
    def has_wick(self):
        return self.wick_x is not None and self.wick_y is not None

    def clean(self):
        if (self.wick_x is None) != (self.wick_y is None):
            raise ValidationError(_("Fill in both wick coordinates or leave both empty."))

    def save(self, *args, **kwargs):
        if self.image and not self.image._committed:
            self.image = to_webp(self.image)
        super().save(*args, **kwargs)
