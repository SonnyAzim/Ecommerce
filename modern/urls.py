from django.urls import path
from . import views

app_name = 'modern'

urlpatterns = [
    path('', views.home, name='home'),
    path('category/', views.category, name='category'),
    path('product/', views.product_detail, name='product_detail'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('blog/', views.blog, name='blog'),
    path('blog/post/', views.blog_post, name='blog_post'),
    path('sale/', views.sale, name='sale'),
    path('faq/', views.faq, name='faq'),
    path('orders/', views.orders, name='orders'),
    path('wishlist/', views.wishlist, name='wishlist'),
    path('profile/', views.profile, name='profile'),
    path('track-order/', views.track_order, name='track_order'),
    path('checkout/', views.checkout, name='checkout'),
    path('cart/', views.cart, name='cart'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('success/', views.success, name='success'),
    path('new-arrivals/', views.new_arrivals, name='new_arrivals'),
    path('404/', views.error_404, name='404'),
]
