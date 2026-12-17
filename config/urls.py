"""URL configuration for the Smart Internship Management System."""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('', include('internships.urls')),
    path('api-auth/', include('rest_framework.urls')),  # DRF Browsable API Login
    path('', RedirectView.as_view(pattern_name='dashboard', permanent=False), name='home'),
]
