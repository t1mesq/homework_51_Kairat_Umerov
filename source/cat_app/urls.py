from django.urls import path

from . import views

app_name = 'cat_app'

urlpatterns = [
    path('', views.home, name='home'),
    path('cat/', views.cat_info, name='cat_info'),
]
