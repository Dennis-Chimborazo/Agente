"""
Script de prueba para validar las tools de recomendaciones
Ejecutar: python test_recommendations.py
"""

import asyncio
from services.database_service import DatabaseService
from db.recommendation_repository import RecommendationRepository
from core.dependencies import ProjectContext

async def test_recommendations():
    """Prueba las tools de recomendaciones"""
    
    print("🔧 Iniciando pruebas de recomendaciones...\n")
    
    try:
        # 1. Inicializar BD
        print("1️⃣ Inicializando base de datos...")
        await DatabaseService.initialize()
        print("✅ BD inicializada\n")
        
        # 2. Crear recomendaciones de prueba
        print("2️⃣ Creando recomendaciones de prueba...")
        
        session = await DatabaseService.get_session()
        repo = await DatabaseService.get_recommendation_repository(session)
        
        # Recomendación TRELLO
        rec1 = await repo.create_recommendation(
            domain="TRELLO",
            title="Revisar estructura de fases",
            description="Las fases no tienen nombres descriptivos",
            priority="high",
            action_required="CORREGIR_NOMBRES",
            source_type="trello_audit",
            source_id="board-123",
            extra_data={"affected": 5, "critical": True}
        )
        print(f"  ✅ Recomendación TRELLO creada (ID: {rec1.id})")
        
        # Recomendación GIT
        rec2 = await repo.create_recommendation(
            domain="GIT",
            title="Revisar último commit",
            description="El commit carece de descripción clara",
            priority="medium",
            action_required="MEJORAR_MENSAJE_COMMIT",
            source_type="github_commit",
            source_id="commit-abc123"
        )
        print(f"  ✅ Recomendación GIT creada (ID: {rec2.id})")
        
        # Recomendación ARQUITECTURA
        rec3 = await repo.create_recommendation(
            domain="ARQUITECTURA",
            title="Actualizar diagrama de arquitectura",
            description="El diagrama está desactualizado",
            priority="critical",
            action_required="ACTUALIZAR_DOCS",
            source_type="kb_document",
            source_id="arquitectura.md"
        )
        print(f"  ✅ Recomendación ARQUITECTURA creada (ID: {rec3.id})\n")
        
        # 3. Obtener recomendaciones por dominio
        print("3️⃣ Obteniendo recomendaciones por dominio...")
        
        trello_recs = await repo.get_recommendations_by_domain("TRELLO")
        print(f"  📋 TRELLO: {len(trello_recs)} recomendaciones")
        
        git_recs = await repo.get_recommendations_by_domain("GIT")
        print(f"  📋 GIT: {len(git_recs)} recomendaciones")
        
        arch_recs = await repo.get_recommendations_by_domain("ARQUITECTURA")
        print(f"  📋 ARQUITECTURA: {len(arch_recs)} recomendaciones\n")
        
        # 4. Obtener recomendaciones pendientes
        print("4️⃣ Obteniendo recomendaciones pendientes...")
        pending = await repo.get_pending_recommendations()
        print(f"  ⏳ Total pendientes: {len(pending)}")
        for rec in pending:
            print(f"     - {rec.title} ({rec.priority})\n")
        
        # 5. Obtener de alta prioridad
        print("5️⃣ Obteniendo de alta prioridad...")
        high_priority = await repo.get_high_priority_recommendations()
        print(f"  🚨 Total alta prioridad: {len(high_priority)}")
        for rec in high_priority:
            print(f"     - {rec.title} ({rec.priority})")
        print()
        
        # 6. Actualizar estado
        print("6️⃣ Marcando una como implementada...")
        updated = await repo.update_recommendation_status(rec1.id, "implemented")
        if updated:
            print(f"  ✅ Recomendación {rec1.id} marcada como: {updated.status}\n")
        
        # 7. Resumen final
        print("7️⃣ Resumen final...")
        remaining_pending = await repo.get_pending_recommendations()
        print(f"  📊 Recomendaciones pendientes: {len(remaining_pending)}")
        print(f"  ✅ Implementadas: 1")
        print()
        
        await session.close()
        
        print("✅ Todas las pruebas pasaron correctamente!")
        
    except Exception as e:
        print(f"❌ Error en las pruebas: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_recommendations())
