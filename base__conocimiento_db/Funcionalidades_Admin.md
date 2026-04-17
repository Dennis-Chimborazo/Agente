# Funcionalidades Administrativas (Web Panel)

Este documento detalla las funciones de gestión para los roles de Administrador y Técnico de GalaxyCell.

## 1. Gestión de Personal (Admin Only)
- **Crear/Bloquear Técnicos:** Registro y control de acceso del equipo técnico.
- **Auditoría:** Revisión del historial de servicios asignados a cada técnico.

## 2. Gestión de Inventario (Admin Only)
- **Marcas y Categorías:** Definición y edición de la estructura organizacional del catálogo.
- **Productos:** Creación, edición y abastecimiento de stock.
- **Imágenes:** Carga y gestión de galerías (una principal y múltiples secundarias).

## 3. Gestión de Servicio Técnico (Admin & Técnico)

### Acciones del Administrador
- **Ver Solicitudes:** Listado completo con filtros (cliente, fecha, estado).
- **Asignar Técnicos:** Delegación de solicitudes al personal activo.
- **Cancelar Servicios:** Cancelación justificada de solicitudes por motivos técnicos o del cliente.

### Acciones del Técnico
- **Actualizar Estado:** El técnico cambia el estado del servicio:
    - *Pendiente -> En diagnóstico -> En reparación -> Finalizado -> Entregado*.
- **Atender Cita:** Registro de atención física o remota de solicitudes asignadas.

## 4. Gestión de Contenido y Supervisión

### Gestión del Blog (Admin & Técnico)
- **Operaciones CRUD:** Crear, editar y eliminar artículos sobre recomendaciones técnicas.
- **Moderación:** Eliminar comentarios inapropiados o irrelevantes.

### Dashboard Interactivo (Opcional - Admin)
- **Indicadores Clave (KPIs):**
    - Productos más vendidos.
    - Usuarios más activos.
    - Ingresos estimados por período.
    - Alerta de Stock bajo.
    - Distribución de servicios por estado.
