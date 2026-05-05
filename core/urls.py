from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
]

urlpatterns += [
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('pages/<slug:slug>/', views.page_detail, name='page_detail'),
] 