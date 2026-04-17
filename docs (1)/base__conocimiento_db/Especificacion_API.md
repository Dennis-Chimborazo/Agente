# Especificación de API REST - GalaxyCell

Este documento establece los estándares de comunicación entre el backend (NestJS) y los frontends (Web/Móvil).

## 1. Estándares Generales
- **URL Base:** `https://api.galaxycell.com/v1`
- **Formato:** JSON (UTF-8).
- **Autenticación:** Header `Authorization: Bearer <Firebase_ID_Token>`.
- **Versionado:** `/v1/` en el path de la URL.

## 2. Códigos de Respuesta
- `200 OK`: Éxito.
- `201 Created`: Recurso creado exitosamente.
- `400 Bad Request`: Error de validación o sintaxis.
- `401 Unauthorized`: Token faltante o inválido.
- `403 Forbidden`: El usuario no tiene permisos para el rol solicitado.
- `404 Not Found`: Recurso no encontrado.
- `500 Internal Server Error`: Error no manejado en el servidor.

## 3. Endpoints Principales (Resumen)

### Autenticación e Identidad
- `POST /auth/sync`: Sincroniza el usuario de Firebase con la base de datos PostgreSQL.
- `GET /users/profile`: Retorna el perfil completo del usuario autenticado.

### Catálogo y Carrito
- `GET /products`: Listado paginado de productos. Query params: `page`, `limit`, `search`, `category`.
- `GET /products/:id`: Detalle completo de un producto con sus imágenes.
- `GET /cart`: Recupera el carrito actual del usuario.
- `POST /cart/items`: Agrega o actualiza un item en el carrito.

### Órdenes y Servicios
- `POST /orders`: Genera una orden a partir del carrito.
- `GET /orders/my`: Historial de órdenes del cliente.
- `POST /services`: Crea una solicitud de servicio técnico.
- `PATCH /services/:id/status`: (Admin/Técnico) Actualiza el estado del servicio.

## 4. Estructura de Error
```json
{
  "statusCode": 400,
  "message": ["nombre no debe estar vacío", "email debe ser un correo válido"],
  "error": "Bad Request",
  "timestamp": "2026-04-12T10:00:00.000Z",
  "path": "/v1/users/register"
}
```
