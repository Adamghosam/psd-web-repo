"""
URL configuration for rtwnet_project project.
"""
from django.contrib import admin
from django.urls import path, include
from dashboard import views as dashboard_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard_views.landing, name='landing'),
    path('dashboard/', include('dashboard.urls')),
    path('accounts/', include('accounts.urls')),
]
