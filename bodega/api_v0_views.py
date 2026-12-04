from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .models import Categoria, Marca, Producto, Ubicacion
from .serializers import (
    CategoriaSerializer,
    MarcaSerializer,
    ProductoSerializer,
    UbicacionSerializer,
    UsuarioActualSerializer,
)


class LoginJWTView(TokenObtainPairView):
    permission_classes = [AllowAny]


class RefreshJWTView(TokenRefreshView):
    permission_classes = [AllowAny]


@api_view(["POST"])
@permission_classes([AllowAny])
def register_jwt_view(request):
    username = (request.data.get("username") or "").strip()
    password = request.data.get("password") or ""
    email = (request.data.get("email") or "").strip()

    if not username or not password:
        return Response(
            {"error": "Debes ingresar 'username' y 'password'."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if len(password) < 6:
        return Response(
            {"error": "La contraseña debe tener al menos 6 caracteres."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {"error": "Ese nombre de usuario ya existe."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = User.objects.create_user(
        username=username,
        password=password,
        email=email,
    )
    refresh = RefreshToken.for_user(user)

    return Response(
        {
            "mensaje": "Cuenta creada correctamente.",
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def auth_me_view(request):
    serializer = UsuarioActualSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def productos_list_create_view(request):
    if request.method == "GET":
        productos = Producto.objects.select_related(
            "categoria", "marca", "ubicacion"
        ).all()
        serializer = ProductoSerializer(productos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = ProductoSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def producto_detail_view(request, sku):
    producto = get_object_or_404(Producto, pk=sku)

    if request.method == "GET":
        serializer = ProductoSerializer(producto)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method in ["PUT", "PATCH"]:
        partial = request.method == "PATCH"
        serializer = ProductoSerializer(
            producto, data=request.data, partial=partial
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    producto.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def catalogos_view(request):
    data = {
        "categorias": CategoriaSerializer(
            Categoria.objects.all(), many=True
        ).data,
        "marcas": MarcaSerializer(Marca.objects.all(), many=True).data,
        "ubicaciones": UbicacionSerializer(
            Ubicacion.objects.all(), many=True
        ).data,
    }
    return Response(data, status=status.HTTP_200_OK)