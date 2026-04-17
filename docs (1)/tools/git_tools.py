from pydantic_ai import RunContext
from core.dependencies import ProjectContext
from core.models import Commit  
from services.git_service import GitService
from services.database_service import DatabaseService
from db.recommendation_repository import RecommendationRepository
from typing import List

def register_git_tools(agent):

    @agent.tool
    async def get_recent_commits(ctx: RunContext[ProjectContext], branch: str = "main", limit: int = 10) -> List[Commit]:
        """
        Obtiene los commits recientes de una rama específica.
        Devuelve una lista de objetos Commit.
        """
        print(f"📂 Obteniendo los {limit} commits recientes de la rama '{branch}'...")
        service = GitService()
        commits = await service.get_recent_commits(limit=limit)
        return commits

    @agent.tool
    async def analyze_commit_vs_task(ctx: RunContext[ProjectContext], ticket_id: str) -> str:
        """
        Analiza si hay commits relacionados con un ticket específico.
        Devuelve un análisis de coherencia entre commits y tareas.
        Guarda recomendación si no hay commits para un ticket.
        """
        print(f"🔍 Analizando commits relacionados con el ticket: {ticket_id}...")
        service = GitService()
        commits = await service.get_recent_commits(limit=20)

        # Filtrar commits que mencionen el ticket_id
        related_commits = [c for c in commits if c.ticket_id == ticket_id]

        if not related_commits:
            # Guardar recomendación si no hay commits
            try:
                session = await DatabaseService.get_session()
                rec_repo = RecommendationRepository(session)
                
                await rec_repo.create_recommendation(
                    domain="GIT",
                    title=f"Ticket {ticket_id} sin commits asociados",
                    description=f"No se encontraron commits relacionados con el ticket {ticket_id}",
                    priority="medium",
                    action_required="CREAR_COMMITS",
                    source_type="github_ticket",
                    source_id=ticket_id,
                    extra_data={"ticket_id": ticket_id}
                )
                
                await session.close()
                print(f"💾 Recomendación guardada para ticket sin commits")
            
            except Exception as e:
                print(f"⚠️ No se pudo guardar recomendación: {e}")
            
            return f"❌ No se encontraron commits relacionados con el ticket {ticket_id}."

        analysis = f"📝 **Análisis de Commits para Ticket {ticket_id}:**\n"
        analysis += f"Commits encontrados: {len(related_commits)}\n\n"
        for commit in related_commits:
            analysis += f"- {commit.hash[:8]}: {commit.message} por {commit.author} el {commit.date.strftime('%Y-%m-%d %H:%M')}\n"
            analysis += f"  Archivos: {', '.join(commit.files_changed)}\n"

        return analysis
    
    @agent.tool
    async def audit_commit_quality(ctx: RunContext[ProjectContext], limit: int = 10) -> dict:
        """
        Audita la calidad de los commits recientes.
        Detecta commits con mensajes pobres, cambios grandes, etc.
        Guarda recomendaciones automáticamente.
        """
        print(f"🔍 Auditando calidad de los últimos {limit} commits...")
        
        service = GitService()
        commits = await service.get_recent_commits(limit=limit)
        
        audit_results = {
            "total_commits": len(commits),
            "issues_detectados": [],
            "recomendaciones_guardadas": 0
        }
        
        session = await DatabaseService.get_session()
        rec_repo = RecommendationRepository(session)
        
        try:
            for commit in commits:
                # Issue 1: Commit sin ticket ID
                if not commit.ticket_id or commit.ticket_id == "":
                    audit_results["issues_detectados"].append(f"⚠️ Commit {commit.hash[:8]} sin referencia de ticket")
                    rec = await rec_repo.create_recommendation(
                        domain="GIT",
                        title="Commit sin referencia de ticket",
                        description=f"El commit {commit.hash[:8]} no tiene referencia a un ticket (ej: [GP-123])",
                        priority="medium",
                        action_required="MEJORAR_MENSAJE_COMMIT",
                        source_type="github_commit",
                        source_id=commit.hash[:8],
                        extra_data={
                            "hash": commit.hash,
                            "author": commit.author,
                            "message": commit.message
                        }
                    )
                    audit_results["recomendaciones_guardadas"] += 1
                
                # Issue 2: Mensaje de commit muy corto
                if len(commit.message) < 10:
                    audit_results["issues_detectados"].append(f"⚠️ Commit {commit.hash[:8]} con mensaje muy corto")
                    rec = await rec_repo.create_recommendation(
                        domain="GIT",
                        title="Mensaje de commit insuficiente",
                        description=f"Mensaje muy corto: '{commit.message}'",
                        priority="low",
                        action_required="MEJORAR_DOCUMENTACION",
                        source_type="github_commit",
                        source_id=commit.hash[:8],
                        extra_data={"hash": commit.hash, "message": commit.message}
                    )
                    audit_results["recomendaciones_guardadas"] += 1
                
                # Issue 3: Muchos archivos cambiados
                if len(commit.files_changed) > 10:
                    audit_results["issues_detectados"].append(f"⚠️ Commit {commit.hash[:8]} modifica {len(commit.files_changed)} archivos")
                    rec = await rec_repo.create_recommendation(
                        domain="GIT",
                        title="Commit muy grande detectado",
                        description=f"El commit modifica {len(commit.files_changed)} archivos, considerar separar en commits más pequeños",
                        priority="medium",
                        action_required="REFACTORIZAR_COMMITS",
                        source_type="github_commit",
                        source_id=commit.hash[:8],
                        extra_data={
                            "hash": commit.hash,
                            "files_count": len(commit.files_changed),
                            "files": commit.files_changed
                        }
                    )
                    audit_results["recomendaciones_guardadas"] += 1
        
        except Exception as e:
            print(f"❌ Error guardando recomendaciones: {e}")
        finally:
            await session.close()
        
        print(f"✅ {audit_results['recomendaciones_guardadas']} recomendaciones guardadas")
        return audit_results
 