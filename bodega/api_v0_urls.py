from django.urls import path
from .api_v0_views import (
    LoginJWTView,
    RefreshJWTView,
    auth_me_view,
    catalogos_view,
    producto_detail_view,
    productos_list_create_view,
    register_jwt_view,
)

urlpatterns = [
    path("auth/login/", LoginJWTView.as_view(), name="api_v0_login"),
    path("auth/register/", register_jwt_view, name="api_v0_register"),
    path("auth/refresh/", RefreshJWTView.as_view(), name="api_v0_refresh"),
    path("auth/me/", auth_me_view, name="api_v0_me"),
    path("catalogos/", catalogos_view, name="api_v0_catalogos"),
    path(
        "productos/", productos_list_create_view, name="api_v0_productos_list"
    ),
    path(
        "productos/<str:sku>/",
        producto_detail_view,
        name="api_v0_producto_detail",
    ),
]