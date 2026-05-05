from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('create-payment-intent/<int:order_id>/', views.create_payment_intent, name='create_payment_intent'),
    path('create-checkout-session/<int:order_id>/', views.create_checkout_session, name='create_checkout_session'),
    path('webhook/stripe/', views.stripe_webhook, name='stripe_webhook'),
    path('success/<int:order_id>/', views.payment_success, name='payment_success'),
    path('failed/<int:order_id>/', views.payment_failed, name='payment_failed'),
    path('test-stripe/', views.test_stripe, name='test_stripe'),
] 