from django.urls import path
from . import views

app_name = 'search'

urlpatterns = [
    path('', views.product_search, name='product_search'),
]

urlpatterns += [
    path('suggest/', views.search_suggest, name='search_suggest'),
    path('track/', views.track_suggestion, name='track_suggestion'),
] 