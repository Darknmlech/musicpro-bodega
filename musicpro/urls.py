from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("bodega.urls")),
    path("api/v0/", include("bodega.api_v0_urls")),
    path("api/v1/", include("bodega.api_v1_urls")),
]