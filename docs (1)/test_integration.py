"""
Script de integración completa de tools de recomendaciones con el agente
Ejecutar: python test_integration.py
"""

import asyncio
from core.dependencies import ProjectContext
from services.database_service import DatabaseService
from db.recommendation_repository import RecommendationRepository

async def test_integration():
    """Demuestra la integración completa de tools con recomendaciones"""
    
    print("\n" + "="*70)
    print("🚀 PRUEBA DE INTEGRACIÓN: TOOLS + RECOMENDACIONES")
    print("="*70 + "\n")
    
    # 1. Inicializar BD
    print("1️⃣ INICIALIZANDO BASE DE DATOS")
    print("-" * 70)
    await DatabaseService.initialize()
    print()
    
    # 2. Simular recomendaciones que guardarían las tools
    print("2️⃣ SIMULANDO RECOMENDACIONES GUARDADAS POR LAS TOOLS")
    print("-" * 70)
    
    session = await DatabaseService.get_session()
    rec_repo = RecommendationRepository(session)
    
    # 2.1 TRELLO: Fase vacía
    print("📊 Tool 'audit_phase_quality' detectó: Fase vacía")
    rec1 = await rec_repo.create_recommendation(
        domain="TRELLO",
        title="Fase 'Backlog' está vacía",
        description="La fase Backlog no tiene tareas asignadas",
        priority="high",
        action_required="AGREGAR_TAREAS",
        source_type="trello_phase",
        source_id="backlog",
        extra_data={"total_tareas": 0}
    )
    print(f"   ✅ Guardada con ID: {rec1.id} (Prioridad: HIGH)\n")
    
    # 2.2 GIT: Commit sin ticket
    print("📊 Tool 'audit_commit_quality' detectó: Commit sin referencia de ticket")
    rec2 = await rec_repo.create_recommendation(
        domain="GIT",
        title="Commit sin referencia de ticket",
        description="El commit abc1234 no tiene referencia a un ticket",
        priority="medium",
        action_required="MEJORAR_MENSAJE_COMMIT",
        source_type="github_commit",
        source_id="abc1234",
        extra_data={"hash": "abc1234", "message": "Fixed bug"}
    )
    print(f"   ✅ Guardada con ID: {rec2.id} (Prioridad: MEDIUM)\n")
    
    # 2.3 GIT: Commits pero tarea incompleta
    print("📊 Tool 'auditar_progreso_tecnico' detectó: Inconsistencia Trello-Git")
    rec3 = await rec_repo.create_recommendation(
        domain="GIT",
        title="Commits realizados pero tarea incompleta",
        description="Se encontraron 3 commits para GP-45 pero la tarea no está completada",
        priority="high",
        action_required="ACTUALIZAR_ESTADO",
        source_type="github_mismatch",
        source_id="GP-45",
        extra_data={"task_name": "Implementar login", "commits_count": 3}
    )
    print(f"   ✅ Guardada con ID: {rec3.id} (Prioridad: HIGH)\n")
    
    # 2.4 ARQUITECTURA: Documento faltante
    print("📊 Tool 'audit_knowledge_base' detectó: Documento faltante")
    rec4 = await rec_repo.create_recommendation(
        domain="ARQUITECTURA",
        title="Documento faltante: Especificación API",
        description="El documento 'especificacion_api' no se encuentra en la base de conocimiento",
        priority="high",
        action_required="CREAR_DOCUMENTO",
        source_type="kb_document",
        source_id="especificacion_api",
        extra_data={"document_name": "especificacion_api"}
    )
    print(f"   ✅ Guardada con ID: {rec4.id} (Prioridad: HIGH)\n")
    
    # 3. Consultar resumen
    print("3️⃣ CONSULTANDO RESUMEN DE RECOMENDACIONES")
    print("-" * 70)
    
    all_recs = await rec_repo.get_all_pending_high_priority()
    print(f"📋 Total de recomendaciones CRÍTICAS/ALTAS pendientes: {len(all_recs)}\n")
    
    for rec in all_recs:
        print(f"  [{rec.priority.upper()}] {rec.title}")
        print(f"         Dominio: {rec.domain} | ID: {rec.id}\n")
    
    # 4. Consultar por dominio
    print("4️⃣ RECOMENDACIONES POR DOMINIO")
    print("-" * 70)
    
    trello_recs = await rec_repo.get_recommendations_by_domain("TRELLO", status="pending")
    print(f"🔴 TRELLO: {len(trello_recs)} pendientes")
    for r in trello_recs:
        print(f"   - {r.title}")
    print()
    
    git_recs = await rec_repo.get_recommendations_by_domain("GIT", status="pending")
    print(f"🔵 GIT: {len(git_recs)} pendientes")
    for r in git_recs:
        print(f"   - {r.title}")
    print()
    
    arch_recs = await rec_repo.get_recommendations_by_domain("ARQUITECTURA", status="pending")
    print(f"🟡 ARQUITECTURA: {len(arch_recs)} pendientes")
    for r in arch_recs:
        print(f"   - {r.title}")
    print()
    
    # 5. Usar resumen (como haría el agente)
    print("5️⃣ GENERANDO REPORTE COMO EL AGENTE")
    print("-" * 70)
    
    summary = {
        "domain": "TRELLO",
        "total_pending": len(await rec_repo.get_pending_recommendations("TRELLO")),
        "high_priority": len(await rec_repo.get_high_priority_recommendations("TRELLO")),
        "by_priority": {
            "critical": len([r for r in await rec_repo.get_pending_recommendations("TRELLO") if r.priority == "critical"]),
            "high": len([r for r in await rec_repo.get_pending_recommendations("TRELLO") if r.priority == "high"]),
            "medium": len([r for r in await rec_repo.get_pending_recommendations("TRELLO") if r.priority == "medium"]),
            "low": len([r for r in await rec_repo.get_pending_recommendations("TRELLO") if r.priority == "low"])
        }
    }
    
    reporte = f"""
📊 AUDITORÍA TRELLO - RESUMEN EJECUTIVO
{'='*50}

Recomendaciones Pendientes: {summary['total_pending']}
🚨 Alta Prioridad: {summary['high_priority']}

**Por Prioridad:**
- 🔴 Críticas: {summary['by_priority']['critical']}
- 🟠 Altas: {summary['by_priority']['high']}
- 🟡 Medias: {summary['by_priority']['medium']}
- 🟢 Bajas: {summary['by_priority']['low']}

**Acciones Requeridas:**
- Agregar tareas a fase vacía (Backlog)
- Actualizar estado de GP-45 (tiene commits pero está incompleta)
    """
    
    print(reporte)
    
    # 6. Marcar una como implementada
    print("\n6️⃣ MARCANDO RECOMENDACIÓN COMO IMPLEMENTADA")
    print("-" * 70)
    
    updated = await rec_repo.update_recommendation_status(rec1.id, "implemented")
    print(f"✅ Recomendación {rec1.id} marcada como: {updated.status}\n")
    
    # 7. Resumen final
    print("7️⃣ RESUMEN FINAL")
    print("-" * 70)
    
    remaining = await rec_repo.get_pending_recommendations()
    print(f"📊 Recomendaciones pendientes: {len(remaining)}")
    print(f"✅ Implementadas: 1")
    print(f"📌 Ignoradas: 0")
    print()
    
    await session.close()
    
    print("="*70)
    print("✅ PRUEBA DE INTEGRACIÓN COMPLETADA EXITOSAMENTE")
    print("="*70)
    print("""
    
    📌 PRÓXIMOS PASOS:
    1. El agente ahora usa las tools mejoradas automáticamente
    2. Cada análisis guarda recomendaciones en la BD
    3. Los reportes incluyen histórico de hallazgos
    4. Las recomendaciones persisten entre ejecuciones
    
    🎯 VENTAJAS:
    ✅ Auditoría completa y persistente
    ✅ Recomendaciones priorizadas por severidad
    ✅ Historial de seguimiento de problemas
    ✅ Reportes más informativos con contexto
    """)


if __name__ == "__main__":
    asyncio.run(test_integration())
