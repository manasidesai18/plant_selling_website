from django.contrib import admin
from .models import Category, Plant, Cart, CartItem, Order, OrderItem, Address, Wishlist, Feedback

# ==========================================
# PLANT ADMIN LAYOUT
# ==========================================
@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'featured')
    list_filter = ('category', 'featured')
    search_fields = ('name',)

# ==========================================
# ORDER ADMIN LAYOUT
# ==========================================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'display_ordered_items', 'total', 'payment_method', 'status', 'created_at')
    list_filter = ('status', 'created_at', 'payment_method')
    search_fields = ('customer_name', 'phone', 'email')
    
    def display_ordered_items(self, obj):
        items = obj.items.all() 
        return ", ".join([f"{item.plant.name} (x{item.quantity})" for item in items])
    
    display_ordered_items.short_description = 'Ordered Items'

# ==========================================
# ADDRESS ADMIN LAYOUT
# ==========================================
@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'user', 'phone', 'address', 'city', 'state', 'pincode', 'created_at')
    list_filter = ('city', 'state', 'created_at')
    search_fields = ('full_name', 'phone', 'pincode', 'address')

# ==========================================
# REGISTER REMAINING MODELS
# ==========================================
admin.site.register(Category)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(OrderItem)
admin.site.register(Wishlist)  # Added this so Wishlist shows up too!
admin.site.register(Feedback)
