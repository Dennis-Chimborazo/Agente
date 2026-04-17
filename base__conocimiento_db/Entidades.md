# Entidades y Modelo de Datos - GalaxyCell

Este documento define la estructura de datos relacional del sistema.

## 1. Diagrama de Entidades (ERD)

```mermaid
erDiagram
    USUARIO ||--o| CARRITO : posee
    USUARIO ||--o{ ORDEN : genera
    USUARIO ||--o{ SERVICIO : solicita
    USUARIO ||--o{ COMENTARIO_BLOG : escribe
    USUARIO ||--o{ TOKEN_NOTIFICACION : registra
    
    PRODUCTO }|--|| CATEGORIA : pertenece
    PRODUCTO }|--|| MARCA : pertenece
    PRODUCTO ||--o{ IMAGEN_PRODUCTO : tiene
    PRODUCTO ||--o{ CARRITO_ITEM : incluye
    PRODUCTO ||--o{ DETALLE_ORDEN : aparece
    
    CARRITO ||--o{ CARRITO_ITEM : contiene
    ORDEN ||--o{ DETALLE_ORDEN : tiene
    
    SERVICIO ||--o{ HISTORIAL_SERVICIO : registra
    SERVICIO ||--o| CALIFICACION_SERVICIO : recibe
    
    BLOG_ARTICULO ||--o{ COMENTARIO_BLOG : tiene
    USUARIO ||--o{ BLOG_ARTICULO : autoriza
```

## 2. Definición de Entidades Principales
1. Usuario
    - Descripción: Almacena la información de clientes, técnicos y administradores.
    - Atributos: id, uidFirebase (vínculo con Firebase Auth), nombre, email, rol (cliente, técnico, admin), isActive.

2. Categoría
    - Descripción: Clasifica los productos tecnológicos.
    - Atributos: id, nombre, descripción (opcional), createdAt, updatedAt, deletedAt.

3. Marca
    - Descripción: Identifica las marcas de los productos.
    - Atributos: id, nombre, descripción (opcional), createdAt, updatedAt, deletedAt.

4. Producto
    - Descripción: Representa los artículos disponibles para la venta.
    - Atributos: id, nombre, descripción, precio, cantidad (stock), categoria_id (FK), marca_id (FK), estado, fecha_creacion.

# Gestión de Ventas y Carrito
5. Imagen Producto
    - Descripción: Gestiona las imágenes asociadas a cada producto.
    - Atributos: id, producto_id (FK), url, es_principal, orden.

6. Carrito
    - Descripción: Representa el carrito de compras persistente de un usuario autenticado.
    - Atributos: id, usuario_id (FK, único), fecha_creacion, fecha_actualizacion.

7. CarritoItem
    - Descripción: Detalla los productos y cantidades agregados al carrito.
    - Atributos: id, carrito_id (FK), producto_id (FK), cantidad, fecha_agregado.

8. Orden (Pedido)
    - Descripción: Registra las órdenes de compra generadas por los clientes.
    - Atributos: id, usuario_id (FK), fecha_creacion, estado (activa, expirada, cancelada, pagada), fecha_expiracion, total, motivo_cancelacion.

9. Detalle Orden
    - Descripción: Contiene los productos incluidos en cada orden con precios del momento.
    - Atributos: id, orden_id (FK), producto_id (FK), cantidad, precio_unitario, subtotal.

# Servicio Técnico
10. Servicio (Solicitud de servicio técnico)
    - Descripción: Almacena solicitudes de reparación o mantenimiento.
    - Atributos: id, usuario_id (FK, cliente), tecnico_id (FK, opcional), fecha_solicitud, tipo_dispositivo, problema_descripcion, estado, motivo_cancelacion.

11. HistorialServicio
    - Descripción: Registra la trazabilidad de cambios de estado de cada servicio.
    - Atributos: id, servicio_id (FK), estado_anterior, estado_nuevo, fecha_cambio, tecnico_id (responsable), comentario.

12. Calificación Servicio
    - Descripción: Permite a los clientes calificar un servicio finalizado.
    - Atributos: id, servicio_id (FK, único), puntuacion (1-5), comentario, fecha_calificacion.

# Contenido y Notificaciones
13. BlogArticulo

    - Descripción: Contiene los artículos informativos del blog.

    - Atributos: id, titulo, contenido, imagen_portada, autor_id (FK), fecha_publicacion, estado.

14. ComentarioBlog
    - Descripción: Registra los comentarios de los usuarios en los artículos.
    - Atributos: id, articulo_id (FK), usuario_id (FK), contenido, fecha_comentario, estado.

15. TokenNotificacion
    - Descripción: Almacena tokens de dispositivos para notificaciones push (FCM).
    - Atributos: id, usuario_id (FK), token, dispositivo, fecha_registro.

16. Anuncio (Opcional)
    - Descripción: Gestiona anuncios mostrados como banners en la aplicación.
    - Atributos: id, titulo, imagen_url, link_destino, fecha_inicio, fecha_fin, activo.

# Resumen de Relaciones Clave
- Usuario: Puede tener múltiples órdenes, servicios, comentarios y tokens; posee un único carrito (1:1).
- Producto: Pertenece a una categoría y marca; puede tener múltiples imágenes.
- Orden: Contiene varios detalles y pertenece a un usuario.
- Servicio: Posee un historial de cambios, una calificación opcional y puede asignarse a un técnico.
- Blog: Un artículo puede recibir múltiples comentarios.
- Nota Técnica: El sistema utilizará PostgreSQL para garantizar la integridad y escalabilidad de los datos.