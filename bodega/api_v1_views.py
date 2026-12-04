from django.contrib.auth.models import User
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .api_v1_cliente import PartnerAPIClient
from .models import (
    DetalleOrden,
    OrdenMovimiento,
    Producto,
    Rol,
    Sucursal,
    TipoMovimiento,
    Usuario,
)
from .serializers import ProductoSerializer


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def v1_productos_catalogo(request):
    productos = Producto.objects.select_related(
        "categoria", "marca", "ubicacion"
    ).all()
    serializer = ProductoSerializer(productos, many=True)
    return Response(
        {
            "sistema_proveedor": "Bodega MusicPro",
            "version": "v1",
            "total": productos.count(),
            "productos": serializer.data,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def v1_producto_stock(request):
    sku = request.query_params.get("sku")
    if sku:
        producto = get_object_or_404(Producto, pk=sku)
        return Response(
            {
                "sku": producto.sku,
                "nombre": producto.nombre,
                "stock_actual": producto.stock_actual,
                "stock_minimo": producto.stock_minimo,
                "disponible": producto.stock_actual > 0,
            },
            status=status.HTTP_200_OK,
        )

    items = [
        {
            "sku": p.sku,
            "nombre": p.nombre,
            "stock_actual": p.stock_actual,
            "stock_minimo": p.stock_minimo,
            "disponible": p.stock_actual > 0,
        }
        for p in Producto.objects.all()
    ]
    return Response(
        {"total": len(items), "stock": items}, status=status.HTTP_200_OK
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def v1_crear_solicitud_productos(request):
    sku = request.data.get("sku")
    cantidad = request.data.get("cantidad")
    sucursal_nombre = request.data.get("sucursal", "Sucursal Externa")
    observaciones = request.data.get(
        "observaciones", "Solicitud recibida vía API /api/v1/"
    )

    if not sku or cantidad is None:
        return Response(
            {"error": "Los campos 'sku' y 'cantidad' son obligatorios."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        cantidad_int = int(cantidad)
        if cantidad_int <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return Response(
            {"error": "La 'cantidad' debe ser un número entero mayor a 0."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    producto = get_object_or_404(Producto, pk=sku)

    rol_api, _ = Rol.objects.get_or_create(nombre="IntegracionAPI")
    usuario_api, _ = Usuario.objects.get_or_create(
        correo_electronico="api_externa@musicpro.cl",
        defaults={
            "nombre_completo": "Usuario Integración API",
            "contrasena": "jwt-api-user",
            "estado_activo": True,
            "rol": rol_api,
        },
    )
    sucursal_obj, _ = Sucursal.objects.get_or_create(
        nombre=sucursal_nombre,
        defaults={"direccion": "Por definir", "telefono": "000000000"},
    )
    tipo_mov, _ = TipoMovimiento.objects.get_or_create(
        nombre="Solicitud Externa",
        defaults={"operacion": "-"},
    )

    orden = OrdenMovimiento.objects.create(
        observaciones=observaciones,
        usuario=usuario_api,
        tipo=tipo_mov,
        sucursal=sucursal_obj,
    )
    detalle = DetalleOrden.objects.create(
        cantidad=cantidad_int,
        orden=orden,
        producto=producto,
    )

    return Response(
        {
            "mensaje": "Solicitud de productos registrada correctamente.",
            "solicitud_id": orden.id,
            "detalle_id": detalle.id,
            "sku": producto.sku,
            "producto": producto.nombre,
            "cantidad_solicitada": cantidad_int,
            "stock_actual_bodega": producto.stock_actual,
            "sucursal": sucursal_obj.nombre,
            "estado": "RECIBIDA",
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def v1_cliente_solicitudes_reposicion(request):
    cliente = PartnerAPIClient()
    resultado = cliente.listar_solicitudes_reposicion()
    if not resultado["ok"]:
        return Response(
            {"error": resultado["error"], "detalle": resultado["data"]},
            status=(
                status.HTTP_502_BAD_GATEWAY
                if resultado["status"] is None
                else resultado["status"]
            ),
        )
    return Response(resultado["data"], status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def v1_cliente_vehiculos_disponibles(request):
    cliente = PartnerAPIClient()
    resultado = cliente.listar_vehiculos_disponibles()
    if not resultado["ok"]:
        return Response(
            {"error": resultado["error"], "detalle": resultado["data"]},
            status=(
                status.HTTP_502_BAD_GATEWAY
                if resultado["status"] is None
                else resultado["status"]
            ),
        )
    return Response(resultado["data"], status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def v1_cliente_confirmar_despacho(request):
    id_solicitud = request.data.get("id_solicitud")
    sku = request.data.get("sku")
    cantidad = request.data.get("cantidad_enviada")
    patente = request.data.get("patente", "")
    sucursal_nombre = request.data.get("sucursal", "Sucursal Externa")

    if not sku or cantidad is None:
        return Response(
            {"error": "Los campos 'sku' y 'cantidad_enviada' son obligatorios."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        cantidad_int = int(cantidad)
        if cantidad_int <= 0:
            raise ValueError()
    except (ValueError, TypeError):
        return Response(
            {"error": "'cantidad_enviada' debe ser un entero mayor a 0."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    producto = get_object_or_404(Producto, pk=sku)
    if producto.stock_actual < cantidad_int:
        return Response(
            {
                "error": "Stock insuficiente en bodega para despachar.",
                "stock_actual": producto.stock_actual,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    cliente = PartnerAPIClient()
    aviso = cliente.enviar_aviso_despacho(
        id_solicitud=id_solicitud,
        sku=sku,
        cantidad_enviada=cantidad_int,
        patente=patente,
    )
    if not aviso["ok"]:
        return Response(
            {"error": aviso["error"], "detalle": aviso["data"]},
            status=(
                status.HTTP_502_BAD_GATEWAY
                if aviso["status"] is None
                else aviso["status"]
            ),
        )

    with transaction.atomic():
        producto.stock_actual -= cantidad_int
        producto.save(update_fields=["stock_actual"])

        rol_api, _ = Rol.objects.get_or_create(nombre="IntegracionAPI")
        usuario_api, _ = Usuario.objects.get_or_create(
            correo_electronico="api_externa@musicpro.cl",
            defaults={
                "nombre_completo": "Usuario Integración API",
                "contrasena": "jwt-api-user",
                "estado_activo": True,
                "rol": rol_api,
            },
        )
        sucursal_obj, _ = Sucursal.objects.get_or_create(
            nombre=sucursal_nombre,
            defaults={"direccion": "Por definir", "telefono": "000000000"},
        )
        tipo_mov, _ = TipoMovimiento.objects.get_or_create(
            nombre="Despacho Externo",
            defaults={"operacion": "-"},
        )
        orden = OrdenMovimiento.objects.create(
            observaciones=(
                f"Despacho solicitud #{id_solicitud} "
                f"(vehículo: {patente or 'N/A'})"
            ),
            usuario=usuario_api,
            tipo=tipo_mov,
            sucursal=sucursal_obj,
        )
        DetalleOrden.objects.create(
            cantidad=cantidad_int,
            orden=orden,
            producto=producto,
        )

    return Response(
        {
            "mensaje": "Aviso de despacho enviado y movimiento registrado en bodega.",
            "orden_id": orden.id,
            "sku": producto.sku,
            "stock_restante": producto.stock_actual,
            "respuesta_externa": aviso["data"],
        },
        status=status.HTTP_201_CREATED,
    )