from django.urls import path
from . import views

urlpatterns = [
    # --- হোম এবং প্রোডাক্ট সেকশন ---
    path('', views.index_view, name='home'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),

    # --- প্রোফাইল এবং ট্র্যাকিং ---
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('Track-Order/', views.Track_Order, name='Track_Order'),

    # --- অথেন্টিকেশন (OTP ভিত্তিক লগইন) ---
    path('login/', views.login_with_otp, name='login'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('logout/', views.logout_view, name='logout'),
    path('change-password/', views.change_password, name='change_password'),

    # --- কার্ট এবং অর্ডার ---
    path('cart/', views.cart_detail, name='cart_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('order/', views.order_view, name='order'), # টেমপ্লেটে এই নাম ব্যবহার হয়েছে

    # --- পেমেন্ট সেকশন (SSLCommerz) ---
    path('payment/success/', views.payment_success, name='payment_success'),
    path('payment/fail/', views.payment_fail, name='payment_fail'),
    path('payment/cancel/', views.payment_cancel, name='payment_cancel'),

    # --- ভেন্ডর (বিক্রেতা) ড্যাশবোর্ড এবং পণ্য ম্যানেজমেন্ট ---
    path('vendor/register/', views.register_vendor, name='register_vendor'),
    path('vendor/dashboard/', views.vendor_dashboard, name='vendor_dashboard'),
    path('vendor/add-product/', views.add_product, name='add_product'),
    path('vendor/edit-product/<int:pk>/', views.edit_product, name='edit_product'),
    path('vendor/delete-product/<int:pk>/', views.delete_product, name='delete_product'),
    path('help-centre/', views.help_centre, name='help_centre'),
    path('add-product/', views.add_product, name='add_product'),
    path('category/<slug:category_slug>/', views.index_view, name='category_filter'),
    path('product-search-autocomplete/', views.product_search_autocomplete, name='product_search_autocomplete'),
    path('submit-review/<int:product_id>/', views.submit_review, name='submit_review'),

]
