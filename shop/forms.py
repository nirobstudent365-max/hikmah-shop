from django import forms
from .models import Order, Vendor, Product, ProductImage
from django.forms import inlineformset_factory

# ১. কাস্টমারদের অর্ডার করার ফর্ম (চেকআউট পেজের জন্য)
class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['name', 'phone', 'email', 'address']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'আপনার নাম লিখুন'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'মোবাইল নম্বর'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ইমেইল এড্রেস'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'পুরো ঠিকানা লিখুন'}),
        }

# ২. বিক্রেতা (Vendor) হিসেবে রেজিস্ট্রেশন করার ফর্ম
class VendorRegistrationForm(forms.ModelForm):
    class Meta:
        model = Vendor
        fields = ['store_name', 'description']
        widgets = {
            'store_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'আপনার দোকানের নাম লিখুন',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'দোকান সম্পর্কে কিছু লিখুন...',
            }),
        }

# ৩. বিক্রেতাদের পণ্য (Product) আপলোড করার ফর্ম
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'name', 'description', 'price', 'old_price', 'stock', 'thumbnail']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'পণ্যের নাম'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'old_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control'}),
            'thumbnail': forms.FileInput(attrs={'class': 'form-control'}),
        }

# ৪. মাল্টিপল ইমেজের জন্য ফর্মসেট (প্রোডাক্ট গ্যালারি)
ProductImageFormSet = inlineformset_factory(
    Product,
    ProductImage,
    fields=['image'],
    extra=5,           # একসাথে ৫টি ইমেজ আপলোডের বক্স দেখাবে
    can_delete=True,   # আপলোড করা ছবি মুছে ফেলার অপশন থাকবে
    widgets={'image': forms.FileInput(attrs={'class': 'form-control'})}
)