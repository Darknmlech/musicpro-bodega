from django.urls import path
from .api_v1_views import (
    v1_cliente_confirmar_despacho,
    v1_cliente_solicitudes_reposicion,
    v1_cliente_vehiculos_disponibles,
    v1_crear_solicitud_productos,
    v1_producto_stock,
    v1_productos_catalogo,
)

urlpatterns = [
    path(
        "productos/", v1_productos_catalogo, name="api_v1_productos_catalogo"
    ),
    path("productos/stock/", v1_producto_stock, name="api_v1_producto_stock"),
    path(
        "solicitudes-productos/",
        v1_crear_solicitud_productos,
        name="api_v1_solicitud_productos",
    ),
    path(
        "externo/solicitudes-reposicion/",
        v1_cliente_solicitudes_reposicion,
        name="api_v1_cliente_solicitudes_reposicion",
    ),
    path(
        "externo/vehiculos-disponibles/",
        v1_cliente_vehiculos_disponibles,
        name="api_v1_cliente_vehiculos_disponibles",
    ),
    path(
        "externo/confirmar-despacho/",
        v1_cliente_confirmar_despacho,
        name="api_v1_cliente_confirmar_despacho",
    ),
]