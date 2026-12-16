from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from orders.models import Order, Product, RefundRequest, User


class AdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.staff = User.objects.create_superuser(username="operator")
        product = Product.objects.create(name="Desk fan", price=25, category="Fans")
        order = Order.objects.create(
            user=cls.staff, product=product, product_name=product.name, amount=25
        )
        refund = RefundRequest.objects.create(
            order=order, user=cls.staff, reason="Damaged"
        )
        cls.records = (cls.staff, product, order, refund)

    def setUp(self):
        self.client.force_login(self.staff)

    def test_admin_pages(self):
        for record, label in zip(
            self.records, ("Superuser", "In stock", "Desk fan", "Damaged")
        ):
            base = f"admin:orders_{record._meta.model_name}"
            with self.subTest(model=base):
                response = self.client.get(reverse(f"{base}_changelist"))
                self.assertContains(response, label)
                self.assertEqual(
                    self.client.get(reverse(f"{base}_add")).status_code, 200
                )
                change = reverse(f"{base}_change", args=[record.pk])
                self.assertEqual(self.client.get(change).status_code, 200)

    def test_product_name_search_on_transactions(self):
        for model in ("order", "refundrequest"):
            url = reverse(f"admin:orders_{model}_changelist")
            self.assertEqual(
                self.client.get(url, {"q": "fan"}).context["cl"].result_count, 1
            )
            self.assertEqual(
                self.client.get(url, {"q": "lamp"}).context["cl"].result_count, 0
            )

    def test_sidebar_links(self):
        response = self.client.get(reverse("admin:orders_order_changelist"))
        groups = response.context["sidebar_navigation"]
        links = [item for group in groups for item in group["items"]]
        self.assertEqual(
            [item["title"] for item in links],
            ["Dashboard", "Orders", "Refund requests", "Products", "Users", "Groups"],
        )
        self.assertEqual(
            [item["title"] for item in links if item["active"]], ["Orders"]
        )
        for item in links:
            self.assertContains(response, f'href="{item["link"]}"')

    def test_sidebar_for_product_viewer(self):
        viewer = User.objects.create_user(username="viewer", is_staff=True)
        viewer.user_permissions.add(Permission.objects.get(codename="view_product"))
        self.client.force_login(viewer)
        response = self.client.get(reverse("admin:index"))
        groups = response.context["sidebar_navigation"]
        self.assertEqual(
            [item["title"] for group in groups for item in group["items"]],
            ["Dashboard", "Products"],
        )
        self.assertNotContains(response, "Access management")
