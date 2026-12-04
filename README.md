# Music Pro - Módulo de Bodega Central y Distribución

Prototipo web desarrollado en Django para la gestión y control de inventarios de Music Pro.

## Integrantes
- Dante

## Características del Sistema
- Autenticación y Seguridad: Sistema de registro e inicio de sesión basado en sesiones de Django para proteger las rutas principales.
- Gestión de Inventario: Control en tiempo real de productos, categorías, marcas, ubicaciones y alertas de stock bajo.
- Trazabilidad: Registro de órdenes y detalles de movimientos de bodega (ingresos y salidas, incluyendo despachos externos).
- Panel de Administración: CRUD completo integrado con el panel de administración de Django (`/admin`).
- API Interna (`/api/v0/`): Endpoints REST con Django REST Framework y autenticación JWT (`SimpleJWT`) para login, registro, perfil (`/auth/me/`), catálogos y CRUD completo de productos con manejo de errores HTTP.
- API de Proveedor (`/api/v1/`): Endpoints protegidos con JWT para consulta de productos, consulta de stock y registro de solicitudes de productos.
- API de Cliente (`/api/v1/externo/...`): Consumo de servicios de sistemas externos mediante `PartnerAPIClient` (`requests`) con autenticación `Authorization: Bearer <token>`, manejo de errores/conexión y actualización de stock y movimientos en la base de datos local.
- Frontend en React (`frontend-bodega`): Interfaz web desarrollada con React y Vite (puerto `5173`) conectada a `/api/v0/` con inicio de sesión/registro JWT y gestión CRUD de inventario.

## Requisitos e Instalación
1. Activar el entorno virtual: `venv\Scripts\activate`
2. Instalar dependencias: `pip install django`, `pip install django faker`, `pip install mysqlclient`
3. Instalar dependencias de API y CORS en Django: `pip install djangorestframework djangorestframework-simplejwt django-cors-headers`
4. Instalar cliente HTTP para integración externa: `pip install requests`
5. Configurar en `musicpro/settings.py` la integración externa (`PARTNER_API_BASE_URL`, `PARTNER_API_TOKEN` y `PARTNER_API_TIMEOUT`) con la URL base y token JWT del sistema compañero.
6. Ejecutar el servidor: `python manage.py runserver`
7. Instalar y ejecutar el frontend React (en `frontend-bodega`):
  - `npm install`
  - `npm run dev`

## Aplicar migraciones de la base de datos
python manage.py migrate

## Poblar la base de datos con datos de prueba
python poblar.py

## Endpoints Principales de la API
### API Interna (`/api/v0/`)
- `POST /api/v0/auth/login/` — Obtener tokens JWT (`access` y `refresh`).
- `POST /api/v0/auth/register/` — Registrar nueva cuenta y obtener tokens JWT.
- `POST /api/v0/auth/refresh/` — Refrescar token `access`.
- `GET /api/v0/auth/me/` — Obtener datos del usuario autenticado.
- `GET /api/v0/catalogos/` — Listar categorías, marcas y ubicaciones.
- `GET`, `POST` `/api/v0/productos/` — Listar o crear productos.
- `GET`, `PUT`, `PATCH`, `DELETE` `/api/v0/productos/<sku>/` — Consultar, actualizar o eliminar un producto por SKU.

### API de Proveedor (`/api/v1/`)
- `GET /api/v1/productos/` — Catálogo de productos disponible para integración.
- `GET /api/v1/productos/stock/` — Consulta de stock por SKU.
- `POST /api/v1/solicitudes-productos/` — Registro de solicitudes de productos.

### API de Cliente (`/api/v1/externo/...`)
- `GET /api/v1/externo/solicitudes-reposicion/` — Consulta solicitudes de reposición del sistema externo.
- `GET /api/v1/externo/vehiculos-disponibles/` — Consulta vehículos/recursos disponibles en el sistema externo.
- `POST /api/v1/externo/confirmar-despacho/` — Envía aviso de despacho al sistema externo, descuenta stock del producto y registra la orden y su detalle en la base de datos.

## Flujo de Navegación
[ Dashboard ] -> [ Inventario ] -> [ Movimientos ] -> [ Frontend React (/api/v0/) ] -> [ Integración Externa (/api/v1/) ]