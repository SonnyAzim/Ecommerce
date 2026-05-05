from django.urls import path
from . import views

app_name = 'customer_service'

urlpatterns = [
    path('faq/', views.faq_view, name='faq'),
]
urlpatterns += [
    path('faq/', views.faq_view, name='faq'),
    path('request-return/<int:order_id>/', views.request_return, name='request_return'),
] 