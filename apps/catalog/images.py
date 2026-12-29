"""Обработка загруженных фото: проверка размера и перевод в WebP."""
from io import BytesIO
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.utils.translation import gettext_lazy as _
from PIL import Image, ImageOps

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
MAX_SIDE = 1600
FORMATS = ("JPEG", "PNG", "WEBP")


def upload_path(instance, filename):
    """Имя от пользователя не используется."""
    return f"products/{uuid4().hex}.webp"


def validate_image_size(file):
    if file.size > MAX_UPLOAD_BYTES:
        raise ValidationError(_("The image must be smaller than 5 MB."))


def validate_image_format(file):
    """Смотрит на содержимое, а не на расширение: TIFF с именем photo.png не пройдёт."""
    if getattr(file, "_committed", False):
        return  # фото уже сохранено и проверено раньше
    try:
        file.seek(0)
        Image.open(file, formats=FORMATS)
        file.seek(0)
    except (OSError, ValueError) as error:
        raise ValidationError(_("Upload a JPG, PNG or WebP photo.")) from error


def to_webp(file):
    """Перекодирование заодно удаляет EXIF и посторонние данные."""
    with Image.open(file, formats=FORMATS) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
    image.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
    buffer = BytesIO()
    image.save(buffer, "WEBP", quality=88, method=5)
    return ContentFile(buffer.getvalue(), name="image.webp")
