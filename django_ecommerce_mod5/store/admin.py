from django.contrib import admin
from .models import *

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1  # Number of extra empty forms for uploading new index images

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'vendor', 'price', 'digital', 'publisher', 'author', 'year']
    search_fields = ['name', 'vendor__shop_name', 'author', 'publisher']
    list_filter = ['vendor', 'digital', 'year']
    fields = ('name', 'vendor', 'price', 'digital', 'image', 'publisher', 'author', 'year', 'description')
    inlines = [ProductImageInline]

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ['shop_name', 'user', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['shop_name', 'user__username']

@admin.register(ProductMessage)
class ProductMessageAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'message', 'created_at']
    search_fields = ['product__name', 'user__username', 'message']
    list_filter = ['created_at']

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

class ShippingAddressInline(admin.StackedInline):
    model = ShippingAddress
    extra = 0
    max_num = 1
    can_delete = False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'date_ordered', 'complete', 'transaction_id']
    inlines = [OrderItemInline, ShippingAddressInline]
    search_fields = ['customer__name', 'transaction_id']

admin.site.register(Customer)
admin.site.register(OrderItem)
admin.site.register(ShippingAddress)
