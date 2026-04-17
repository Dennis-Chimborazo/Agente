# Funcionalidades Core del Sistema

Este documento detalla los servicios transversales y procesos automáticos que sustentan la plataforma.

## 1. Gestión de Autenticación (Firebase)
**Resumen:** Sistema centralizado para el control de acceso y seguridad de identidades.
**Flujo:**
1. El usuario ingresa credenciales (Email/Password).
2. Firebase Authentication valida y retorna un Token JWT.
3. La aplicación usa el Token para autorizar peticiones al backend.
**Dependencias:** Firebase Auth, Conexión a Internet.

## 2. Sistema de Notificaciones Push (FCM)
**Resumen:** Comunicación en tiempo real mediante Firebase Cloud Messaging.
**Eventos:**
- Confirmación de servicios técnicos y órdenes de compra.
- Actualización de estados (Reparación -> Finalizado).
- Avisos de promociones y nuevos productos.
**Dependencias:** Firebase Cloud Messaging (FCM).

## 3. Procesos Automáticos (Backend)

### Cancelación Automática de Órdenes
**Resumen:** Libera stock de órdenes no pagadas tras 48 horas.
**Flujo:**
1. Tarea programada (Cron Job) se ejecuta cada hora.
2. Identifica órdenes "Activas" con >48h de creación.
3. Cambia estado a "Expirada" e incrementa el stock disponible.

### Paginación de Catálogo
**Resumen:** Carga incremental de productos para optimizar rendimiento.
**Flujo:**
1. El cliente solicita una página (ej. 20 items).
2. Al llegar al final del scroll, se solicita la siguiente página.
**Dependencias:** API con soporte `page` y `limit`.

## 4. Gestión de Publicidad (Opcional)
**Resumen:** Monetización mediante anuncios no intrusivos en el catálogo y blog.
**Restricción:** No se muestran en flujos críticos (pago o registro).
