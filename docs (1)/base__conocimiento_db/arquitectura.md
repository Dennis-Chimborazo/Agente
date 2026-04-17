# Arquitectura de Software - GalaxyCell

Este sistema se basa en los principios de **Clean Architecture** para garantizar desacoplamiento, mantenibilidad y escalabilidad.

## 1. Stack Tecnológico
- **Backend:** NestJS (Node.js framework) con TypeScript.
- **Base de Datos:** PostgreSQL (Relacional) para integridad de datos.
- **ORM:** TypeORM para la gestión de entidades y migraciones.
- **Frontend Admin (Web):** React.js con TypeScript y Vite.
- **Frontend App (Móvil):** Flutter o Kotlin (según decisión del equipo móvil).
- **Servicios Cloud:** Firebase (Auth, Cloud Messaging, Storage para imágenes).
- **Comunicación:** API RESTful (JSON).

## 2. Estructura de Proyecto (Backend)
```text
src/
├── core/               # Lógica de negocio (Entities, Use Cases)
│   ├── entities/       # Definición de datos pura
│   └── use-cases/      # Reglas de negocio independientes de frameworks
├── modules/            # Implementación (NestJS Modules)
│   ├── users/
│   ├── products/
│   └── services/
├── infrastructure/     # Adaptadores externos (Database, Firebase, Mailers)
│   ├── persistence/    # Repositorios TypeORM
│   └── providers/      # Firebase, AWS, etc.
└── shared/             # DTOs, Decorators, Guards, Utils
```

## 3. Estándares y Reglas
1. **Entidades:** No deben contener lógica de persistencia (Decoradores @Entity solo en la capa de persistencia si se usa Clean Architecture estricta o compartidos si es pragmática).
2. **Controladores:** Su única responsabilidad es recibir la petición, llamar al servicio (Use Case) y retornar la respuesta.
3. **Validación:** Todo input debe ser validado usando `class-validator` en los DTOs.
4. **Manejo de Errores:** Centralizado mediante Filtros de Excepción (Exception Filters) para respuestas HTTP uniformes.
5. **Seguridad:** JWT (generado por Firebase o backend propio) para proteger rutas mediante Guards.
