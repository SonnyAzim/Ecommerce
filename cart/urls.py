from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.cart_view, name='cart'),
    path('add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('add-ajax/<int:product_id>/', views.add_to_cart, name='add_to_cart_ajax'),
    path('update/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('remove/<int:item_id>/', views.remove_cart_item, name='remove_cart_item'),
    path('remove-coupon/', views.remove_coupon, name='remove_coupon'),
    path('clear/', views.clear_cart, name='clear_cart'),
] 