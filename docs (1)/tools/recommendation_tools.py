from pydantic_ai import RunContext
from pydantic import BaseModel, Field
from typing import Optional, Literal
from core.dependencies import ProjectContext
from services.database_service import DatabaseService
from db.recommendation_repository import RecommendationRepository


class SaveRecommendationRequest(BaseModel):
    """Modelo para solicitar guardar una recomendación"""
    title: str = Field(description="Título de la recomendación")
    description: str = Field(description="Descripción detallada de la recomendación")
    priority: Literal["low", "medium", "high", "critical"] = Field(
        default="medium",
        description="Prioridad de la recomendación"
    )
    action_required: Optional[str] = Field(
        None,
        description="Acción específica recomendada (ej: 'MOVER_TAREA', 'CREAR_SUBTAREA', 'REVISAR_CÓDIGO')"
    )
    source_id: Optional[str] = Field(
        None,
        description="ID del item relacionado (ej: task_id, commit_id)"
    )
    source_type: Optional[str] = Field(
        None,
        description="Tipo de fuente (ej: 'trello_task', 'github_commit', 'code_review')"
    )
    extra_data: Optional[dict] = Field(
        None,
        description="Datos adicionales como JSON (ej: {'url': 'http://...', 'assignee': 'user@email.com'})"
    )


class RecommendationResponse(BaseModel):
    """Respuesta al guardar una recomendación"""
    id: int
    domain: str
    title: str
    status: str
    message: str


def register_recommendation_tools(agent):
    """Registra las tools de recomendación en el agente"""
    
    @agent.tool
    async def save_recommendation(
        ctx: RunContext[ProjectContext],
        request: SaveRecommendationRequest
    ) -> RecommendationResponse:
        """
        Guarda una recomendación en la base de datos según el dominio actual del agente.
        
        Esta herramienta permite al agente persistir recomendaciones que serán
        consultadas posteriormente para auditorías e informes.
        
        Parámetros:
        - title: Título corto de la recomendación
        - description: Descripción detallada
        - priority: Prioridad (low/medium/high/critical)
        - action_required: Acción a tomar
        - source_id: ID del item relacionado
        - source_type: Tipo de fuente
        - metadata: Datos adicionales
        """
        print(f"💾 Guardando recomendación en dominio: {ctx.deps.dominio}")
        
        try:
            session = await DatabaseService.get_session()
            repo = await DatabaseService.get_action_repository(session)
            rec_repo = RecommendationRepository(session)
            
            # Verificar si ya existe una recomendación igual pendiente
            existing = await rec_repo.find_duplicate_recommendation(
                domain=ctx.deps.dominio,
                title=request.title,
                description=request.description,
                source_id=request.source_id,
                source_type=request.source_type,
                action_required=request.action_required
            )
            
            if existing:
                await session.close()
                return RecommendationResponse(
                    id=existing.id,
                    domain=existing.domain,
                    title=existing.title,
                    status=existing.status,
                    message=f"⚠️ Recomendación ya existe (ID: {existing.id}). No se creó duplicado."
                )
            
            recommendation = await rec_repo.create_recommendation(
                domain=ctx.deps.dominio,
                title=request.title,
                description=request.description,
                priority=request.priority,
                source_id=request.source_id,
                source_type=request.source_type,
                action_required=request.action_required,
                extra_data=request.extra_data
            )
            
            await session.close()
            
            return RecommendationResponse(
                id=recommendation.id,
                domain=recommendation.domain,
                title=recommendation.title,
                status=recommendation.status,
                message=f"✅ Recomendación guardada con éxito (ID: {recommendation.id})"
            )
        
        except Exception as e:
            print(f"❌ Error al guardar recomendación: {str(e)}")
            raise
    
    @agent.tool
    async def get_pending_recommendations(
        ctx: RunContext[ProjectContext]
    ) -> list[dict]:
        """
        Obtiene todas las recomendaciones pendientes del dominio actual.
        
        Útil para revisar qué acciones recomendadas no se han implementado aún.
        """
        print(f"📋 Obteniendo recomendaciones pendientes del dominio: {ctx.deps.dominio}")
        
        try:
            session = await DatabaseService.get_session()
            rec_repo = RecommendationRepository(session)
            
            recommendations = await rec_repo.get_pending_recommendations(
                domain=ctx.deps.dominio
            )
            
            await session.close()
            
            result = []
            for rec in recommendations:
                result.append({
                    "id": rec.id,
                    "title": rec.title,
                    "description": rec.description,
                    "priority": rec.priority,
                    "action_required": rec.action_required,
                    "created_at": rec.created_at.isoformat()
                })
            
            return result
        
        except Exception as e:
            print(f"❌ Error al obtener recomendaciones: {str(e)}")
            return []
    
    @agent.tool
    async def get_high_priority_recommendations(
        ctx: RunContext[ProjectContext]
    ) -> list[dict]:
        """
        Obtiene recomendaciones de ALTA PRIORIDAD del dominio actual.
        
        Crítico para identificar problemas que requieren atención inmediata.
        """
        print(f"🚨 Obteniendo recomendaciones de alta prioridad: {ctx.deps.dominio}")
        
        try:
            session = await DatabaseService.get_session()
            rec_repo = RecommendationRepository(session)
            
            recommendations = await rec_repo.get_high_priority_recommendations(
                domain=ctx.deps.dominio
            )
            
            await session.close()
            
            result = []
            for rec in recommendations:
                result.append({
                    "id": rec.id,
                    "title": rec.title,
                    "description": rec.description,
                    "priority": rec.priority,
                    "action_required": rec.action_required,
                    "status": rec.status,
                    "created_at": rec.created_at.isoformat()
                })
            
            return result
        
        except Exception as e:
            print(f"❌ Error al obtener recomendaciones de alta prioridad: {str(e)}")
            return []
    
    @agent.tool
    async def mark_recommendation_implemented(
        ctx: RunContext[ProjectContext],
        recommendation_id: int
    ) -> dict:
        """
        Marca una recomendación como implementada.
        
        Parámetros:
        - recommendation_id: ID de la recomendación a marcar como implementada
        """
        print(f"✅ Marcando recomendación {recommendation_id} como implementada")
        
        try:
            session = await DatabaseService.get_session()
            rec_repo = RecommendationRepository(session)
            
            updated = await rec_repo.update_recommendation_status(
                recommendation_id,
                "implemented"
            )
            
            await session.close()
            
            if updated:
                return {
                    "id": updated.id,
                    "status": updated.status,
                    "message": "✅ Recomendación marcada como implementada"
                }
            else:
                return {
                    "id": recommendation_id,
                    "status": "error",
                    "message": f"❌ Recomendación no encontrada (ID: {recommendation_id})"
                }
        
        except Exception as e:
            print(f"❌ Error al marcar recomendación: {str(e)}")
            return {
                "id": recommendation_id,
                "status": "error",
                "message": f"❌ Error: {str(e)}"
            }
        
    @agent.tool
    async def get_recommendation_summary(
        ctx: RunContext[ProjectContext]
    ) -> dict:

        print(f"📊 Generando resumen de recomendaciones para: {ctx.deps.dominio}")

        try:
            session = await DatabaseService.get_session()
            rec_repo = RecommendationRepository(session)

            domain = ctx.deps.dominio or "GENERAL"

            pending = await rec_repo.get_pending_recommendations(domain)
            high_priority = await rec_repo.get_high_priority_recommendations(domain)

            summary = {
                "domain": domain,   # 👈 FIX AQUÍ
                "total_pending": len(pending),
                "high_priority_count": len(high_priority),
                "by_priority": {
                    "critical": len([r for r in pending if r.priority == "critical"]),
                    "high": len([r for r in pending if r.priority == "high"]),
                    "medium": len([r for r in pending if r.priority == "medium"]),
                    "low": len([r for r in pending if r.priority == "low"])
                },
                "high_priority_items": [
                    {"id": r.id, "title": r.title, "priority": r.priority}
                    for r in high_priority[:5]
                ]
            }

            await session.close()
            return summary

        except Exception as e:
            print(f"❌ Error al generar resumen: {str(e)}")
            return {
                "domain": "GENERAL",
                "error": str(e),
                "total_pending": 0,
                "high_priority_count": 0
            }