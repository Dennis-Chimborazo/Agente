# 📚 Integración de Base de Datos - Guía Rápida

## Estructura

- **models.py**: Definición del modelo `Action`
- **conection.py**: Configuración de conexión con SQLite async
- **repository.py**: Repositorio para operaciones CRUD
- **database_service.py**: Servicio principal para gestionar la BD
- **examples.py**: Ejemplos de uso

## Cómo Usar

### 1. Inicializar la BD
```python
from services.database_service import DatabaseService

await DatabaseService.initialize()
```

### 2. Crear una acción
```python
from services.database_service import DatabaseService

session = await DatabaseService.get_session()
repo = await DatabaseService.get_action_repository(session)

action = await repo.create_action(
    name="Revisar código",
    description="Revisar PR #45",
    source="github",
    source_id="PR-45",
    status="pending"
)
```

### 3. Obtener acciones
```python
# Todas las acciones pendientes
pending = await repo.get_all_actions(status="pending")

# Acciones de una fuente específica
trello_actions = await repo.get_actions_by_source("trello")

# Una acción por ID
action = await repo.get_action(1)
```

### 4. Actualizar estado
```python
updated = await repo.update_action_status(action_id, "done")
```

### 5. Eliminar una acción
```python
deleted = await repo.delete_action(action_id)
```

## Modelo de Datos

```python
class Action(Base):
    id: int (Primary Key)
    name: str (Requerido)
    description: str | None
    source: str | None  # trello | github | kb
    source_id: str | None
    status: str  # pending | done | ignored (default: pending)
    created_at: datetime (UTC)
    updated_at: datetime (UTC)
```

## Base de Datos

- **Tipo**: SQLite async (aiosqlite)
- **Archivo**: `./agent.db`
- **Inicialización automática**: Se crea al iniciar la aplicación

## Integración en Core

La BD se inicializa automáticamente en `main.py` cuando ejecutas la aplicación:

```python
async def main():
    await DatabaseService.initialize()
    # ... resto del código
```

## Fuentes Permitidas

- `trello`: Acciones desde Trello
- `github`: Acciones desde Git/GitHub
- `kb`: Acciones desde la base de conocimiento
- `None`: Otras fuentes
