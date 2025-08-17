from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("users.urls")),
    path("api/access/", include("access_control.urls")),
    path("api/business/", include("business_objects.urls")),
]
