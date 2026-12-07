"""
URL configuration for Smarak Haldar Executive Portfolio.
Note: Standard /admin/ and guessable admin URLs explicitly return a clean 404
without exposing URLconf details, while the secret ADMIN_URL_PATH routes to Django Admin.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path
from portfolio.views import decoy_admin_not_found

urlpatterns = [
    # Shield common guessable admin paths so DEBUG=True never reveals urlpatterns
    re_path(
        r'^(?:admin|django-admin|superadmin|administrator|wp-admin|backend|cms|portal)(?:/.*)?$',
        decoy_admin_not_found,
        name='decoy_admin_404',
    ),
    # Secret non-guessable Django Super Admin route
    path(settings.ADMIN_URL_PATH, admin.site.urls),
    path('', include('portfolio.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
