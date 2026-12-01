from django.contrib import admin
from unfold.admin import ModelAdmin

from orders.models import Order, Product, RefundRequest, User


@admin.register(User)
class UserAdmin(ModelAdmin):
    pass


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    pass


@admin.register(Order)
class OrderAdmin(ModelAdmin):
    pass


@admin.register(RefundRequest)
class RefundRequestAdmin(ModelAdmin):
    pass
