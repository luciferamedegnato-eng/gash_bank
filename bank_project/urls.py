"""
URL configuration for bank_project.
Bank Management System - All URL patterns
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Local views
from bank_app import views as bank_views

urlpatterns = [
    # place specific admin view before including admin.site.urls so it isn't swallowed
    # Admin dashboard route (app view) - placed before admin.site.urls so it's matched
    path('admin/dashboard/', admin.site.admin_view(bank_views.admin_dashboard), name='admin_dashboard'),
    path('admin/dashboard-stats/', admin.site.admin_view(bank_views.admin_dashboard_stats), name='admin_dashboard_stats'),
    path('admin/visual-dashboard/', admin.site.admin_view(bank_views.visual_dashboard), name='visual_dashboard'),
    path('admin/', admin.site.urls),
    path('', include('bank_app.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

