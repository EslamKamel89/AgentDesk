from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.utils.text import Truncator
from unfold.admin import ModelAdmin
from unfold.decorators import display
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from orders.models import Order, Product, RefundRequest, User


class OperationsAdmin(ModelAdmin):
    list_per_page = 25
    list_filter_submit = True
    show_full_result_count = False


@admin.register(User)
class UserAdmin(DjangoUserAdmin, OperationsAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm
    list_display = ("account", "role", "is_active", "date_joined", "last_login")
    list_filter = ("is_active", "is_staff", "is_superuser", "groups", "date_joined")
    search_help_text = "Search by username, name or email"
    readonly_fields = ("last_login", "date_joined")

    @display(description="Account", ordering="username", header=True)
    def account(self, obj):
        return obj.get_full_name() or obj.username, obj.email or obj.username

    @display(description="Role", label={"Superuser": "warning", "Staff": "info"})
    def role(self, obj):
        if obj.is_superuser:
            return "Superuser"
        return "Staff" if obj.is_staff else "Customer"


@admin.register(Product)
class ProductAdmin(OperationsAdmin):
    list_display = ("name", "category", "price", "availability")
    list_filter = ("in_stock", "category")
    search_fields = ("name", "category", "description")
    search_help_text = "Search by product, category or description"
    ordering = ("name",)
    fieldsets = (
        ("Product details", {"fields": ("name", "category", "description")}),
        ("Pricing and availability", {"fields": (("price", "in_stock"),)}),
    )

    @display(
        description="Stock",
        ordering="in_stock",
        label={"In stock": "success", "Out of stock": "danger"},
    )
    def availability(self, obj):
        return "In stock" if obj.in_stock else "Out of stock"


class RequestAdmin(OperationsAdmin):
    ordering = ("-created_at", "-pk")
    readonly_fields = ("created_at", "updated_at")
    list_fullwidth = True

    @display(
        description="Status",
        ordering="status",
        label={
            "Pending": "warning",
            "Shipped": "info",
            "Delivered": "success",
            "Canceled": "danger",
            "Approved": "success",
            "Rejected": "danger",
        },
    )
    def status_badge(self, obj):
        return obj.get_status_display()


@admin.register(Order)
class OrderAdmin(RequestAdmin):
    list_display = (
        "summary",
        "user",
        "amount",
        "status_badge",
        "shipment",
        "created_at",
    )
    list_select_related = ("user",)
    list_filter = ("status", "carrier", "created_at")
    search_fields = (
        "id__exact",
        "product_name",
        "user__username",
        "user__email",
        "tracking_number",
    )
    search_help_text = "Search by order ID, product, username, email or tracking number"
    autocomplete_fields = ("user", "product")
    fieldsets = (
        (
            "Order details",
            {"fields": ("user", "product", "product_name", ("amount", "status"))},
        ),
        ("Delivery", {"fields": (("carrier", "tracking_number"), "delivery")}),
        ("Activity", {"fields": (("created_at", "updated_at"),)}),
    )

    @display(description="Order", ordering="id", header=True)
    def summary(self, obj):
        return f"Order #{obj.pk}", obj.product_name

    @display(description="Shipment", ordering="carrier", header=True)
    def shipment(self, obj):
        return obj.carrier or "—", obj.tracking_number


@admin.register(RefundRequest)
class RefundRequestAdmin(RequestAdmin):
    list_display = (
        "summary",
        "user",
        "order_amount",
        "status_badge",
        "reason_preview",
        "created_at",
    )
    list_select_related = ("order", "user")
    list_filter = ("status", "created_at")
    search_fields = (
        "id__exact",
        "order__id__exact",
        "order__product_name",
        "user__username",
        "user__email",
        "reason",
    )
    search_help_text = (
        "Search by refund or order ID, product, username, email or reason"
    )
    autocomplete_fields = ("order", "user")
    fieldsets = (
        ("Purchase", {"fields": ("order", "user")}),
        ("Refund review", {"fields": ("reason", "status")}),
        ("Activity", {"fields": (("created_at", "updated_at"),)}),
    )

    @display(description="Refund", ordering="id", header=True)
    def summary(self, obj):
        return f"Refund #{obj.pk} · Order #{obj.order_id}", obj.order.product_name

    @display(description="Order amount", ordering="order__amount")
    def order_amount(self, obj):
        return obj.order.amount

    @display(description="Reason")
    def reason_preview(self, obj):
        return Truncator(obj.reason).chars(60) or "—"
