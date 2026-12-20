from django.contrib import admin
from django.utils.html import format_html

from .models import Order, Product, RefundRequest


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('thumbnail', 'name', 'category', 'price', 'in_stock')
    list_filter = ('category', 'in_stock')
    search_fields = ('name', 'description', 'category')

    @admin.display(description='Image')
    def thumbnail(self, obj):
        if not obj.image:
            return '—'
        return format_html(
            '<img src="{}" alt="" width="40" height="40" style="object-fit:cover;border-radius:4px;" />',
            obj.image.url,
        )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product_name', 'amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('product_name', 'tracking_number', 'user__username')
    raw_id_fields = ('user', 'product')


@admin.register(RefundRequest)
class RefundRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'user', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('reason', 'user__username')
    raw_id_fields = ('order', 'user')
