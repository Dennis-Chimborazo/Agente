"""
Script de prueba para validar que la base de datos está correctamente integrada
Ejecutar: python test_db.py
"""

import asyncio
from services.database_service import DatabaseService
from db.examples import (
    guardar_accion_ejemplo,
    obtener_acciones_pendientes,
    marcar_accion_completada,
    obtener_acciones_por_fuente
)

async def test_database():
    """Prueba la integración completa de la BD"""
    
    print("🔧 Iniciando pruebas de base de datos...\n")
    
    try:
        # 1. Inicializar BD
        print("1️⃣ Inicializando base de datos...")
        await DatabaseService.initialize()
        print("✅ BD inicializada\n")
        
        # 2. Crear acciones de prueba
        print("2️⃣ Creando acciones de prueba...")
        
        accion1 = await guardar_accion_ejemplo(
            nombre="Revisar arquitectura",
            descripcion="Validar modelo de datos",
            fuente="kb",
            source_id="arch-001"
        )
        
        accion2 = await guardar_accion_ejemplo(
            nombre="Integrar Trello",
            descripcion="Obtener tarjetas del tablero",
            fuente="trello",
            source_id="board-123"
        )
        
        accion3 = await guardar_accion_ejemplo(
            nombre="Revisar último commit",
            descripcion="Verificar cambios en models.py",
            fuente="github",
            source_id="commit-abc123"
        )
        print()
        
        # 3. Obtener acciones pendientes
        print("3️⃣ Obteniendo acciones pendientes...")
        await obtener_acciones_pendientes()
        print()
        
        # 4. Marcar una como completada
        print("4️⃣ Marcando acción como completada...")
        if accion1:
            await marcar_accion_completada(accion1.id)
        print()
        
        # 5. Obtener por fuente
        print("5️⃣ Obteniendo acciones por fuente (Trello)...")
        await obtener_acciones_por_fuente("trello")
        print()
        
        print("✅ Todas las pruebas pasaron correctamente!")
        
    except Exception as e:
        print(f"❌ Error en las pruebas: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_database())
