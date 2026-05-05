from django.urls import path
from . import views

urlpatterns = [
    path('secure-upload-2025-07-25/', views.banner_create, name='banner_create'),
] 