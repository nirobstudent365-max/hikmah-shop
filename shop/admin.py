from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, UserProfile, Category, Product,
    ProductImage, Cart, Order, Vendor, OrderItem, FAQ, Review
)

# --- কাস্টম অ্যাকশন: ভেন্ডর ভেরিফাই করার জন্য ---
@admin.action(description='Verify selected vendors')
def make_verified(modeladmin, request, queryset):
    queryset.update(is_verified=True)

@admin.action(description='Unverify selected vendors')
def make_unverified(modeladmin, request, queryset):
    queryset.update(is_verified=False)


# ১. কাস্টম ইউজার অ্যাডমিন
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'phone_number', 'is_staff')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Extra Info', {'fields': ('phone_number',)}),
    )


# ২. ইউজার প্রোফাইল অ্যাডমিন
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    # 'store_name' এখন ভেন্ডর মডেলে আছে, তাই এখান থেকে বাদ দেওয়া হয়েছে
    list_display = ('user', 'is_vendor', 'phone')
    list_filter = ('is_vendor',)


# ৩. ভেন্ডর অ্যাডমিন (ভেরিফিকেশন অপশনসহ)
@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = ('store_name', 'user', 'is_verified', 'is_active', 'created_at')
    list_editable = ('is_verified', 'is_active')
    search_fields = ('store_name', 'user__username', 'user__email')
    list_filter = ('is_verified', 'is_active', 'created_at')
    actions = [make_verified, make_unverified] # এক ক্লিকে ভেরিফাই করার বাটন


# ৪. ইনলাইন ইমেজ (প্রোডাক্ট পেজেই ছবি আপলোড করার জন্য)
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


# ৫. ক্যাটাগরি অ্যাডমিন
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


# ৬. প্রোডাক্ট অ্যাডমিন
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'vendor', 'category', 'price', 'stock', 'created_at')
    list_filter = ('category', 'vendor', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('price', 'stock')
    inlines = [ProductImageInline]

    fieldsets = (
        ('General Info', {'fields': ('vendor', 'category', 'name', 'description')}),
        ('Pricing & Stock', {'fields': ('price', 'old_price', 'stock')}),
        ('Media', {'fields': ('thumbnail',)}),
    )


# ৭. রিভিউ অ্যাডমিন
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')


# ৮. কার্ট অ্যাডমিন
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'quantity')


# ৯. অর্ডার এবং অর্ডার আইটেম (ইনলাইন ভিউসহ)
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'phone', 'total_price', 'status', 'is_paid', 'created_at']
    list_filter = ['status', 'is_paid', 'created_at']
    search_fields = ['name', 'phone', 'address', 'email']
    inlines = [OrderItemInline] # অর্ডারের ভেতরেই প্রোডাক্টের লিস্ট দেখাবে


# ১০. FAQ অ্যাডমিন
@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question', 'answer')