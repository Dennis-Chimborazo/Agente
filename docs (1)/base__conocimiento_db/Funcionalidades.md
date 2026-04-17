# Funcionalidades del Sistema GalaxyCell

Este documento es el índice maestro de las capacidades del sistema. Las funcionalidades se dividen según su ámbito de aplicación y rol del usuario.

## [Funcionalidades Core (Servicios Transversales)](./Funcionalidades_Core.md)
*Contiene la infraestructura compartida por todas las plataformas.*
- **Autenticación:** Gestión de identidad con Firebase Auth.
- **Notificaciones:** Mensajería Push mediante FCM.
- **Procesos Automáticos:** Cancelación de órdenes y paginación.

## [Funcionalidades para el Cliente (App Móvil)](./Funcionalidades_Cliente.md)
*Funciones orientadas al usuario final (B2C).*
- **E-Commerce:** Gestión de catálogo, carrito y órdenes de compra.
- **Servicio Técnico:** Solicitud, seguimiento y calificación de reparaciones.
- **Blog:** Consulta de recomendaciones y participación en comentarios.

## [Funcionalidades Administrativas (Panel Web)](./Funcionalidades_Admin.md)
*Funciones de gestión y ejecución técnica (B2B/Interno).*
- **Gestión de Inventario:** Control de marcas, categorías, productos y stock.
- **Gestión de Servicios:** Asignación de técnicos y actualización de estados.
- **Gestión de Contenido:** Publicación de artículos en el blog y moderación.
- **Dashboard:** Visualización de métricas de negocio e indicadores técnicos.
