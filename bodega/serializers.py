from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Categoria, Marca, Ubicacion, Producto


class UsuarioActualSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "first_name", "last_name", "email"]


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nombre", "descripcion"]


class MarcaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Marca
        fields = ["id", "nombre", "contacto"]


class UbicacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ubicacion
        fields = ["id", "zona", "pasillo", "estante"]


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(
        source="categoria.nombre", read_only=True
    )
    marca_nombre = serializers.CharField(
        source="marca.nombre", read_only=True
    )

    class Meta:
        model = Producto
        fields = [
            "sku",
            "nombre",
            "stock_actual",
            "stock_minimo",
            "precio",
            "categoria",
            "categoria_nombre",
            "marca",
            "marca_nombre",
            "ubicacion",
        ]

    def validate_stock_actual(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "El stock actual no puede ser negativo."
            )
        return value

    def validate_precio(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "El precio debe ser mayor que cero."
            )
        return value