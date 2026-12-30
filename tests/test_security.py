from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, override_settings
from PIL import Image

from apps.catalog.models import Product, ProductImage

from .base import MEDIA, ShopTestCase


class SecurityTests(ShopTestCase):
    def test_headers(self):
        response = self.client.get("/ru/")
        policy = response["Content-Security-Policy"]
        self.assertIn("script-src 'self'", policy)
        self.assertNotIn("unsafe", policy)
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertIn("camera=()", response["Permissions-Policy"])

    def test_pages_have_no_inline_code(self):
        self.add(self.pinecone)
        for path in ("", f"candle/{self.pinecone.pk}/", "cart/", "nothing/"):
            html = self.client.get(f"/ru/{path}").content.decode()
            for bad in (" style=", " onclick=", "<style", "javascript:"):
                self.assertNotIn(bad, html)

    def test_post_requires_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(f"/ru/cart/add/{self.pinecone.pk}/").status_code, 403)
        self.assertEqual(client.post("/ru/cart/update/").status_code, 403)

    def test_cart_changes_only_by_post(self):
        self.assertEqual(self.client.get(f"/ru/cart/add/{self.pinecone.pk}/").status_code, 405)

    def test_cart_cookie_flags(self):
        self.add(self.pinecone)
        cookie = self.client.cookies["ke_cart"]
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")

    def test_input_and_content_are_escaped(self):
        attack = "<script>alert(1)</script>"
        self.assertNotContains(self.client.get("/ru/", {"q": attack}), attack)
        self.assertNotContains(self.client.get("/ru/", {"q": '"><img src=x>'}), "<img src=x>")
        product = Product.objects.get(pk=self.pinecone.pk)
        product.name_ru = product.description_ru = attack
        product.save()
        self.assertNotContains(self.client.get(f"/ru/candle/{product.pk}/"), attack)

    def test_theme_cookie_is_checked(self):
        self.client.cookies["theme"] = '"><script>'
        self.assertNotContains(self.client.get("/ru/"), "data-theme=")

    def test_language_switch_does_not_leave_site(self):
        response = self.client.post("/i18n/setlang/", {"language": "ru", "next": "https://evil.example/"})
        self.assertEqual(response.url, "/")

    def test_admin_locks_after_failed_logins(self):
        get_user_model().objects.create_superuser("boss", "", "right-password-1")
        for _attempt in range(5):
            response = self.client.post("/admin/login/", {"username": "boss", "password": "wrong"})
        self.assertEqual(response.status_code, 429)
        response = self.client.post("/admin/login/", {"username": "boss", "password": "right-password-1"})
        self.assertEqual(response.status_code, 429)

    @override_settings(PROXY_COUNT=1)
    def test_fake_address_does_not_help_to_guess_password(self):
        get_user_model().objects.create_superuser("boss", "", "right-password-1")
        for attempt in range(5):
            response = self.client.post(
                "/admin/login/",
                {"username": "boss", "password": "wrong"},
                headers={"x-forwarded-for": f"1.2.3.{attempt}, 203.0.113.7"},
            )
        self.assertEqual(response.status_code, 429)


@override_settings(MEDIA_ROOT=MEDIA.name)
class UploadTests(ShopTestCase):
    def photo(self, file):
        return ProductImage(product=self.pinecone, image=file)

    def test_photo_is_reencoded_and_renamed(self):
        buffer = BytesIO()
        Image.new("RGB", (3000, 1000), "red").save(buffer, "PNG")
        photo = self.photo(SimpleUploadedFile("../../evil.png", buffer.getvalue() + b"<script>"))
        photo.full_clean()
        photo.save()
        self.assertRegex(photo.image.name, r"^products/[0-9a-f]{32}\.webp$")
        self.assertEqual((photo.width, photo.height), (1600, 533))
        self.assertNotIn(b"<script>", photo.image.read())

    def test_wrong_files_are_rejected(self):
        tiff = BytesIO()
        Image.new("RGB", (5, 5)).save(tiff, "TIFF")
        with self.assertRaises(ValidationError):
            self.photo(SimpleUploadedFile("photo.png", tiff.getvalue())).full_clean()
        with self.assertRaises(ValidationError):
            self.photo(SimpleUploadedFile("shell.svg", b"<svg onload=alert(1)>")).full_clean()
        with self.assertRaises(ValidationError):
            self.photo(SimpleUploadedFile("big.png", b"0" * (5 * 1024 * 1024 + 1))).full_clean()
