"""
Ejemplo de cómo usar la base de datos en tu aplicación

Este módulo muestra cómo integrar las acciones con la base de datos
"""

from services.database_service import DatabaseService
from db.models import Action

async def guardar_accion_ejemplo(
    nombre: str,
    descripcion: str,
    fuente: str,
    source_id: str
):
    """Ejemplo: Guardar una acción en la base de datos"""
    session = await DatabaseService.get_session()
    try:
        repo = await DatabaseService.get_action_repository(session)
        
        action = await repo.create_action(
            name=nombre,
            description=descripcion,
            source=fuente,  # "trello", "github", "kb"
            source_id=source_id,
            status="pending"
        )
        
        print(f"✅ Acción guardada: {action.name} (ID: {action.id})")
        return action
        
    finally:
        await session.close()


async def obtener_acciones_pendientes():
    """Ejemplo: Obtener todas las acciones pendientes"""
    session = await DatabaseService.get_session()
    try:
        repo = await DatabaseService.get_action_repository(session)
        
        acciones = await repo.get_all_actions(status="pending")
        
        print(f"📋 Acciones pendientes: {len(acciones)}")
        for accion in acciones:
            print(f"  - {accion.name} (Fuente: {accion.source})")
        
        return acciones
        
    finally:
        await session.close()


async def marcar_accion_completada(action_id: int):
    """Ejemplo: Marcar una acción como completada"""
    session = await DatabaseService.get_session()
    try:
        repo = await DatabaseService.get_action_repository(session)
        
        action = await repo.update_action_status(action_id, "done")
        
        if action:
            print(f"✅ Acción marcada como completada: {action.name}")
        else:
            print(f"❌ Acción no encontrada (ID: {action_id})")
        
        return action
        
    finally:
        await session.close()


async def obtener_acciones_por_fuente(fuente: str):
    """Ejemplo: Obtener acciones de una fuente específica"""
    session = await DatabaseService.get_session()
    try:
        repo = await DatabaseService.get_action_repository(session)
        
        acciones = await repo.get_actions_by_source(fuente)  # "trello", "github", "kb"
        
        print(f"🔍 Acciones de {fuente}: {len(acciones)}")
        for accion in acciones:
            print(f"  - {accion.name} ({accion.status})")
        
        return acciones
        
    finally:
        await session.close()
