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
        data = self.product_form_data(self.pinecone)
        data |= {"images-TOTAL_FORMS": 4, "images-3-product": self.pinecone.pk, "images-3-order": 3}
        data["images-3-image"] = SimpleUploadedFile("new.jpg", buffer.getvalue())
        response = self.client.post(f"/admin/catalog/product/{self.pinecone.pk}/change/", data)
        self.assertEqual(response.status_code, 302, getattr(response, "context", None) and response.context["errors"])
        self.assertEqual(self.pinecone.images.count(), 4)

    def test_option_photo_is_uploaded_and_shown(self):
        value = self.value(self.pinecone, "Молочный")
        url = f"/admin/catalog/optionvalue/{value.pk}/change/"
        data = {"group": value.group_id, "color": value.color, "scene": "", "order": 0}
        data |= {f"name_{code}": "Молочный" for code in ("ru", "uz", "en")}
        self.assertEqual(self.client.post(url, data | {"image": SimpleUploadedFile("a.jpg", b"<script>")}).status_code, 200)
        buffer = BytesIO()
        Image.new("RGB", (40, 40), "white").save(buffer, "PNG")
        response = self.client.post(url, data | {"image": SimpleUploadedFile("a.png", buffer.getvalue())})
        self.assertEqual(response.status_code, 302)
        value.refresh_from_db()
        self.assertTrue(value.image.name.endswith(".webp"))
        self.assertContains(self.client.get("/admin/catalog/optionvalue/"), value.image.url)

    def product_form_data(self, product):
        page = self.client.get(f"/admin/catalog/product/{product.pk}/change/")
        data = {}
        forms = [page.context["adminform"].form]
        for inline in page.context["inline_admin_formsets"]:
            forms += [inline.formset.management_form, *inline.formset.forms]
        for field in (field for form in forms for field in form):
            value = field.value()
            if value is not None and value is not False and field.name != "image":
                data[field.html_name] = value
        return data

    def test_ticks_change_options_and_keep_surcharges(self):
        option = self.mini.options.get(value__name_ru="Жёлтый")
        dropped, added = self.value(self.mini, "Лаванда"), OptionValue.objects.get(name_ru="Алый")
        data = self.product_form_data(self.mini)
        data["option_set"] = [pk for pk in data["option_set"] if pk != dropped.pk] + [added.pk]
        response = self.client.post(f"/admin/catalog/product/{self.mini.pk}/change/", data)
        self.assertEqual(response.status_code, 302)
        self.assertFalse(self.mini.options.filter(value=dropped).exists())
        self.assertTrue(self.mini.options.filter(value=added).exists())
        self.assertEqual(self.mini.options.get(pk=option.pk).extra_price, 10_000)

    def test_new_product_with_ticks(self):
        scent = OptionValue.objects.get(name_ru="Лаванда")
        data = {"category": self.mini.category_id, "price": 50_000, "is_active": "on", "in_stock": "on", "order": 0}
        data |= {f"{name}_ru": "Проба" for name in ("name", "summary", "description")}
        data |= {"option_set": [scent.pk], "images-TOTAL_FORMS": 0, "images-INITIAL_FORMS": 0}
        response = self.client.post("/admin/catalog/product/add/", data)
        self.assertEqual(response.status_code, 302, getattr(response, "context", None) and response.context["errors"])
        self.assertEqual(Product.objects.get(name_ru="Проба").options.get().value, scent)

    def test_dashboard_counts_products_without_photo(self):
        self.mini.images.all().delete()
        self.assertContains(self.client.get("/admin/"), "?photo=no")
        page = self.client.get("/admin/catalog/product/?photo=no")
        self.assertEqual([product.pk for product in page.context["cl"].result_list], [self.mini.pk])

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
