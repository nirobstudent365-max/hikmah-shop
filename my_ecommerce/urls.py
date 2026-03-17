from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns # ভাষা পরিবর্তনের জন্য

# ১. সাধারণ ইউআরএল (যেখানে /en/ বা /bn/ থাকবে না)
urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
    # PWA এর ইউআরএলগুলো এখানে রাখলে /manifest.json সরাসরি কাজ করবে
    path('', include('pwa.urls')),
]

# ২. ল্যাঙ্গুয়েজ প্রিফিক্স সহ ইউআরএল (যেমন: /en/admin/ বা /bn/shop/)
urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', include('shop.urls')), # আপনার শপ অ্যাপের সব ইউআরএল
)

# ৩. স্ট্যাটিক এবং মিডিয়া ফাইল কনফিগারেশন
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)