from io import BytesIO

from django.contrib.admin.models import LogEntry
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from tablib import Dataset

from apps.catalog.models import Category, OptionGroup, OptionValue, Product
from apps.catalog.resources import ProductResource

from .base import ShopTestCase


class AdminTests(ShopTestCase):
    def setUp(self):
        self.client.force_login(
            get_user_model().objects.create_superuser("boss", "", "right-password-1"),
            backend="django.contrib.auth.backends.ModelBackend",
        )

    def test_pages_open(self):
        pages = ["", "core/sitesettings/1/change/", "admin/logentry/", "axes/accessattempt/"]
        for model, name in ((Product, "product"), (Category, "category"), (OptionGroup, "optiongroup"), (OptionValue, "optionvalue")):
            pages += [f"catalog/{name}/", f"catalog/{name}/add/", f"catalog/{name}/{model.objects.first().pk}/change/"]
        pages += [f"catalog/{name}/{action}/" for name in ("product", "category", "optionvalue") for action in ("import", "export")]
        for page in pages:
            self.assertEqual(self.client.get(f"/admin/{page}").status_code, 200, page)

    def test_search_is_case_insensitive(self):
        self.assertContains(self.client.get("/admin/catalog/product/?q=ШИШКА"), "Зимняя шишка")

    def test_action_is_logged(self):
        self.client.post(
            "/admin/catalog/product/", {"action": "hide_from_site", "_selected_action": [self.pinecone.pk]}
        )
        self.pinecone.refresh_from_db()
        self.assertFalse(self.pinecone.is_active)
        self.assertEqual(LogEntry.objects.count(), 1)

    def test_photo_upload_through_form(self):
        buffer = BytesIO()
        Image.new("RGB", (40, 50), "red").save(buffer, "JPEG")
        page = self.client.get(f"/admin/catalog/product/{self.pinecone.pk}/change/")
        data = {}
        forms = [page.context["adminform"].form, *(f for s in page.context["inline_admin_formsets"] for f in (s.formset.management_form, *s.formset.forms))]
        for form in forms:
            for field in form:
                value = field.value()
                if value is not None and value is not False and field.name != "image":
                    data[field.html_name] = value
        data |= {"images-TOTAL_FORMS": 2, "images-1-product": self.pinecone.pk, "images-1-order": 1}
        data["images-1-image"] = SimpleUploadedFile("new.jpg", buffer.getvalue())
        response = self.client.post(f"/admin/catalog/product/{self.pinecone.pk}/change/", data)
        self.assertEqual(response.status_code, 302, getattr(response, "context", None) and response.context["errors"])
        self.assertEqual(self.pinecone.images.count(), 2)

    def test_log_is_read_only(self):
        self.assertEqual(self.client.get("/admin/admin/logentry/add/").status_code, 403)

    def test_export_then_import(self):
        data = ProductResource().export()
        self.assertEqual(len(data), 9)
        rows = Dataset(headers=data.headers)
        for row in data.dict:
            row["price"] = 99_000
            rows.append([row[header] for header in data.headers])
        result = ProductResource().import_data(rows, raise_errors=True)
        self.assertFalse(result.has_errors() or result.has_validation_errors())
        self.assertEqual(Product.objects.filter(price=99_000).count(), 9)

    def test_import_rejects_bad_price(self):
        data = Dataset(headers=["id", "price"])
        data.append([self.pinecone.pk, "0"])
        self.assertTrue(ProductResource().import_data(data).has_validation_errors())
