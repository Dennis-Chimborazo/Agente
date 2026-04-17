from pydantic_ai import RunContext
from core.dependencies import ProjectContext
from services.knowledge_base_service import read_knowledge_base_impl, list_knowledge_base_topics_impl
from services.database_service import DatabaseService
from db.recommendation_repository import RecommendationRepository


def register_base_tools(agent):
    @agent.tool
    async def read_knowledge_base(ctx: RunContext[ProjectContext], topic: str) -> str:
        """
        Lee archivos de la base de conocimiento.
        """
        print(f"📚 Leyendo base de conocimiento para el topic: {topic}...")
        return await read_knowledge_base_impl(ctx, topic)

    @agent.tool
    async def list_knowledge_base_topics(ctx: RunContext[ProjectContext]) -> list[str]:
        """
        Lista todos los topics disponibles en la base de conocimiento.
        """
        print("📚 Listando topics disponibles en la base de conocimiento...")
        return await list_knowledge_base_topics_impl(ctx)
    
    @agent.tool
    async def audit_knowledge_base(ctx: RunContext[ProjectContext]) -> dict:
        """
        Audita la base de conocimiento para detectar documentos faltantes o desactualizados.
        Guarda recomendaciones automáticamente.
        """
        print("🔍 Auditando base de conocimiento...")
        
        topics = await list_knowledge_base_topics_impl(ctx)
        
        # Temas críticos que siempre deben existir
        critical_topics = [
            "arquitectura",
            "especificacion_api",
            "historias_usuario",
            "funcionalidades_core"
        ]
        
        audit_results = {
            "total_topics": len(topics),
            "critical_topics_missing": [],
            "recomendaciones_guardadas": 0
        }
        
        session = await DatabaseService.get_session()
        rec_repo = RecommendationRepository(session)
        
        try:
            # Verificar temas críticos
            topics_lower = [t.lower().replace(" ", "_") for t in topics]
            
            for critical in critical_topics:
                if critical.lower() not in topics_lower:
                    audit_results["critical_topics_missing"].append(critical)
                    
                    rec = await rec_repo.create_recommendation(
                        domain="ARQUITECTURA",
                        title=f"Documento faltante: {critical}",
                        description=f"El documento '{critical}' no se encuentra en la base de conocimiento",
                        priority="high",
                        action_required="CREAR_DOCUMENTO",
                        source_type="kb_document",
                        source_id=critical,
                        extra_data={"document_name": critical}
                    )
                    audit_results["recomendaciones_guardadas"] += 1
            
            # Verificar si hay documentos desactualizados
            for topic in topics:
                try:
                    content = await read_knowledge_base_impl(ctx, topic)
                    
                    # Detectar documentos vacíos
                    if not content or len(content.strip()) < 100:
                        rec = await rec_repo.create_recommendation(
                            domain="ARQUITECTURA",
                            title=f"Documento incompleto: {topic}",
                            description=f"El documento '{topic}' está vacío o tiene contenido insuficiente",
                            priority="medium",
                            action_required="COMPLETAR_DOCUMENTO",
                            source_type="kb_document",
                            source_id=topic,
                            extra_data={"document_name": topic, "content_length": len(content) if content else 0}
                        )
                        audit_results["recomendaciones_guardadas"] += 1
                
                except Exception:
                    # Si hay error al leer, guardar recomendación
                    rec = await rec_repo.create_recommendation(
                        domain="ARQUITECTURA",
                        title=f"Documento con error: {topic}",
                        description=f"No se pudo leer el documento '{topic}'",
                        priority="medium",
                        action_required="REVISAR_DOCUMENTO",
                        source_type="kb_document",
                        source_id=topic,
                        extra_data={"document_name": topic}
                    )
                    audit_results["recomendaciones_guardadas"] += 1
        
        except Exception as e:
            print(f"❌ Error auditando base de conocimiento: {e}")
        finally:
            await session.close()
        
        print(f"✅ {audit_results['recomendaciones_guardadas']} recomendaciones guardadas")
        return audit_results