# Funcionalidades para el Cliente (App Móvil)

Este documento describe las acciones que el usuario final puede realizar en la aplicación móvil de GalaxyCell.

## 1. Gestión de Usuario
### Crear Usuario
- **Resumen:** Registro de nuevos clientes para habilitar compras y servicios.
- **Flujo:** Formulario -> Validación -> Creación en Firebase.

## 2. Catálogo y Compras (E-Commerce)
### Exploración de Productos
- **Ver Catálogo:** Listado de productos disponibles.
- **Detalle de Producto:** Galería de imágenes, ficha técnica, precio y stock.
- **Búsqueda y Filtrado (Opcional):** Búsqueda por nombre, marca, categoría o rango de precios.

### Ciclo de Orden de Compra
- **Gestión de Carrito:** Agregar, modificar cantidades y eliminar productos (Persiste al cerrar la app).
- **Generar Orden:** Crea reserva temporal (48h) y descuenta stock.
- **Historial de Órdenes:** Lista cronológica de órdenes con su estado (Vigente, Expirada, Pagada).
- **Cancelar Orden:** El usuario puede liberar el stock de una orden activa voluntariamente.

## 3. Servicio Técnico
### Solicitud y Seguimiento
- **Solicitar Servicio:** Formulario para reparaciones, mantenimiento o actualizaciones.
- **Consultar Estado:** Seguimiento en tiempo real de la solicitud asignada.
- **Historial de Servicio:** Detalle de todos los cambios de estado registrados por los técnicos.

### Retroalimentación
- **Calificar Servicio:** Sistema de 1-5 estrellas y comentarios opcionales una vez finalizado el servicio.

## 4. Blog e Interacción
### Consultar Contenido
- **Artículos:** Acceso a guías sobre problemas recurrentes y recomendaciones técnicas.
- **Comentarios:** El usuario registrado puede participar en la sección de comentarios de cada artículo.
