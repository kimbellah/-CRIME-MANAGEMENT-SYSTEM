# accounts/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='accounts_home'),
]
