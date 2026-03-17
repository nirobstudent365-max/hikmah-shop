import requests
import random
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db.models import Sum, Avg  # Avg ইমপোর্ট করা হয়েছে গড় রেটিং এর জন্য
from django.http import HttpResponse, JsonResponse

# মডেল ও ফর্ম ইমপোর্ট
from .models import (
    Product, Category, Order, Cart, Vendor,
    OrderItem, UserProfile, ProductImage, FAQ, Review  # Review মডেলটি এখানে থাকতে হবে
)
from .forms import VendorRegistrationForm, OrderForm, ProductForm, ProductImageFormSet

User = get_user_model()


# --- ১. হোম পেজ ও সার্চ ---
def index_view(request, category_slug=None):
    categories = Category.objects.all()
    products = Product.objects.all()
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)
    context = {'categories': categories, 'products': products}
    return render(request, 'shop/index.html', context)


def help_centre(request):
    lang = request.GET.get('lang', 'en')
    faqs = FAQ.objects.all()
    return render(request, 'shop/help_centre.html', {'faqs': faqs, 'lang': lang})


def product_search_autocomplete(request):
    query = request.GET.get('term', '')
    products = Product.objects.filter(name__icontains=query)[:5]

    results = []
    for product in products:
        # thumbnail ফিল্ড ব্যবহার করা হয়েছে
        img_url = product.thumbnail.url if product.thumbnail else '/static/images/default.png'

        product_json = {
            'name': product.name,
            'image': img_url,
            'url': f"/product/{product.pk}/",
            'price': str(product.price)
        }
        results.append(product_json)

    return JsonResponse(results, safe=False)


# --- ২. অথেন্টিকেশন ও প্রোফাইল ---
def login_with_otp(request):
    if request.method == "POST":
        email = request.POST.get('email')
        if email:
            otp = str(random.randint(100000, 999999))
            request.session['otp'] = otp
            request.session['email'] = email
            send_mail("আপনার লগইন ওটিপি", f"আপনার ওটিপি: {otp}", settings.EMAIL_HOST_USER, [email])
            messages.success(request, "ইমেইলে ওটিপি পাঠানো হয়েছে।")
            return redirect('verify_otp')
    return render(request, 'shop/login.html')


@csrf_exempt
def verify_otp(request):
    if request.method == "POST":
        otp_received = request.POST.get('otp')
        otp_sent = request.session.get('otp')
        email = request.session.get('email')
        if otp_sent == otp_received:
            user, created = User.objects.get_or_create(email=email)
            if created:
                user.username = email.split('@')[0]
                user.save()
            UserProfile.objects.get_or_create(user=user)
            login(request, user)
            del request.session['otp']
            return redirect('home')
    return render(request, 'shop/verify_otp.html')


@login_required
def register_vendor(request):
    if Vendor.objects.filter(user=request.user).exists():
        return redirect('vendor_dashboard')
    if request.method == 'POST':
        form = VendorRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            vendor = form.save(commit=False)
            vendor.user = request.user
            vendor.save()
            return redirect('vendor_dashboard')
    else:
        form = VendorRegistrationForm()
    return render(request, 'shop/register_vendor.html', {'form': form})


# --- ৩. প্রোডাক্ট ডিটেইল ও রিভিউ (Updated) ---
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    gallery_images = product.images.all()
    reviews = product.reviews.all().order_by('-created_at')

    # গড় রেটিং ক্যালকুলেশন
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    avg_rating = round(avg_rating, 1)

    # --- Related Products Logic (Advanced) ---
    # একই ক্যাটাগরির অন্য প্রোডাক্টগুলো ফিল্টার করা (বর্তমানটি বাদে)
    related_products_qs = Product.objects.filter(category=product.category).exclude(pk=pk)

    # যদি একই ক্যাটাগরিতে অন্তত ৪টি প্রোডাক্ট থাকে, তবে র‍্যান্ডমলি ৪টি দেখাবে
    # আর যদি কম থাকে, তবে যা আছে তাই দেখাবে
    related_products_list = list(related_products_qs)
    if len(related_products_list) >= 4:
        related_products = random.sample(related_products_list, 4)
    else:
        related_products = related_products_list

    # বোনাস লজিক: যদি ক্যাটাগরিতে কোনো রিলেটেড প্রোডাক্ট না পাওয়া যায়,
    # তবে অন্য যেকোনো ক্যাটাগরি থেকে ৪টি লেটেস্ট প্রোডাক্ট দেখাবে (যাতে জায়গাটি খালি না থাকে)
    if not related_products:
        related_products = Product.objects.exclude(pk=pk).order_by('-id')[:4]
    # ------------------------------------------

    context = {
        'product': product,
        'gallery_images': gallery_images,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'review_count': reviews.count(),
        'related_products': related_products,  # এটি অবশ্যই context-এ থাকতে হবে
    }
    return render(request, 'shop/product_detail.html', context)

@login_required
def submit_review(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, id=product_id)
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')

        # রিভিউ ডাটাবেসে সেভ করা
        Review.objects.create(
            product=product,
            user=request.user,
            rating=rating,
            comment=comment
        )
        messages.success(request, "আপনার মূল্যবান রিভিউটির জন্য ধন্যবাদ!")
        return redirect('product_detail', pk=product.pk)
    return redirect('home')


# --- ৪. কার্ট ও অর্ডার ---
@login_required
def cart_detail(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in cart_items)
    return render(request, 'shop/cart.html', {'cart_items': cart_items, 'total': total})


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart_detail')


def Track_Order(request):
    order, error_message = None, None
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        try:
            if request.user.is_authenticated:
                order = Order.objects.get(id=order_id, user=request.user)
            else:
                order = Order.objects.get(id=order_id)
        except:
            error_message = "অর্ডার পাওয়া যায়নি।"
    return render(request, 'shop/track_order.html', {'order': order, 'error_message': error_message})


# --- ৫. পেমেন্ট (SSLCommerz) ---
@login_required
def order_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total_amount = sum(item.product.price * item.quantity for item in cart_items)
    if request.method == "POST":
        order = Order.objects.create(
            user=request.user, name=request.POST.get('name'),
            phone=request.POST.get('phone'), email=request.POST.get('email'),
            address=request.POST.get('address'), total_price=total_amount
        )
        return initiate_payment(request, order.id)
    return render(request, 'shop/order_file.html', {'total': total_amount, 'cart_items': cart_items})


def initiate_payment(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    url = "https://sandbox.sslcommerz.com/gwprocess/v4/api.php"
    post_data = {
        'store_id': 'testbox', 'store_passwd': 'qwerty',
        'total_amount': float(order.total_price), 'currency': "BDT",
        'tran_id': f"TRAN_{order.id}", 'success_url': f"http://{request.get_host()}/payment/success/",
        'fail_url': f"http://{request.get_host()}/payment/fail/",
        'cancel_url': f"http://{request.get_host()}/payment/cancel/",
        'cus_name': order.name, 'cus_email': order.email or "test@mail.com",
        'cus_phone': order.phone, 'cus_add1': order.address,
        'cus_city': "Dhaka", 'cus_country': "Bangladesh",
    }
    response = requests.post(url, data=post_data)
    response_data = response.json()
    if response_data.get('status') == 'SUCCESS':
        return redirect(response_data['GatewayPageURL'])
    return render(request, 'shop/error.html', {'message': "পেমেন্ট গেটওয়েতে সমস্যা।"})


@csrf_exempt
def payment_success(request):
    if request.method == 'POST':
        tran_id = request.POST.get('tran_id')
        order_id = tran_id.split('_')[1]
        order = get_object_or_404(Order, id=order_id)
        order.is_paid = True
        order.save()
        Cart.objects.filter(user=order.user).delete()
        return render(request, 'shop/success.html', {'order': order})
    return redirect('home')


# --- ৬. ভেন্ডর ও ড্যাশবোর্ড ---
@login_required
def vendor_dashboard(request):
    products = Product.objects.filter(vendor__user=request.user)
    return render(request, 'shop/vendor_dashboard.html', {'products': products, 'total_sales': 5000})

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # পাসওয়ার্ড পরিবর্তনের পর ইউজার যাতে লগ-আউট না হয়ে যায়
            update_session_auth_hash(request, user)
            messages.success(request, 'আপনার পাসওয়ার্ড সফলভাবে পরিবর্তন করা হয়েছে!')
            return redirect('profile')
        else:
            messages.error(request, 'অনুগ্রহ করে নিচের ভুলগুলো সংশোধন করুন।')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'shop/change_password.html', {'form': form})


@login_required
def add_product(request):
    try:
        # ১. চেক করা হচ্ছে ইউজার ভেন্ডর কি না
        vendor = Vendor.objects.get(user=request.user)
    except Vendor.DoesNotExist:
        # ভেন্ডর প্রোফাইল না থাকলে রেজিস্ট্রেশন পেজে পাঠাবে
        messages.warning(request, "Please register as a vendor first.")
        return redirect('register_vendor')

    # ২. চেক করা হচ্ছে অ্যাডমিন ভেন্ডরকে ভেরিফাই করেছে কি না
    # (ধরে নিচ্ছি আপনার মডেলে is_verified নামের একটি BooleanField আছে)
    if not vendor.is_verified:
        return render(request, 'shop/not_verified.html', {
            'message': "You are not a verified vendor. Please wait for admin approval."
        })

    # ৩. ভেন্ডর ভেরিফাইড হলে প্রোডাক্ট অ্যাড করার লজিক
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        formset = ProductImageFormSet(request.POST, request.FILES)

        if form.is_valid() and formset.is_valid():
            product = form.save(commit=False)
            product.vendor = vendor
            product.save()

            formset.instance = product
            formset.save()

            messages.success(request, "Product added successfully!")
            return redirect('vendor_dashboard')
    else:
        form = ProductForm()
        formset = ProductImageFormSet()

    return render(request, 'shop/add_product.html', {
        'form': form,
        'formset': formset
    })

@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk, vendor__user=request.user)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        formset = ProductImageFormSet(request.POST, request.FILES, instance=product)
        if form.is_valid() and formset.is_valid():
            form.save();
            formset.save()
            return redirect('vendor_dashboard')
    else:
        form, formset = ProductForm(instance=product), ProductImageFormSet(instance=product)
    return render(request, 'shop/edit_product.html', {'form': form, 'formset': formset, 'product': product})


@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk, vendor__user=request.user)
    if request.method == "POST":
        product.delete()
        return redirect('vendor_dashboard')
    return render(request, 'shop/delete_confirm.html', {'product': product})


@login_required
def profile(request):
    orders = Order.objects.filter(user=request.user).order_by('-id')
    return render(request, 'shop/profile.html', {'orders': orders})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def edit_profile(request):
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.email = request.POST.get('email')
        user.save()

        # প্রোফাইল মডেল আপডেট (যদি অতিরিক্ত ডাটা থাকে)
        profile = user.userprofile
        profile.phone = request.POST.get('phone')
        profile.address = request.POST.get('address')
        profile.save()

        messages.success(request, 'আপনার প্রোফাইল আপডেট করা হয়েছে!')
        return redirect('profile')

    return render(request, 'shop/edit_profile.html')

# পেমেন্ট ফেইল করলে এই ভিউটি দেখাবে
@csrf_exempt
def payment_fail(request):
    return render(request, 'shop/error.html', {
        'message': "দুঃখিত, আপনার পেমেন্টটি সফল হয়নি। আবার চেষ্টা করুন।"
    })

# পেমেন্ট ক্যানসেল করলে এই ভিউটি দেখাবে
@csrf_exempt
def payment_cancel(request):
    return render(request, 'shop/error.html', {
        'message': "আপনি পেমেন্ট প্রক্রিয়াটি বাতিল করেছেন।"
    })