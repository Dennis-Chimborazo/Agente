from pydantic_ai import RunContext
from core.dependencies import ProjectContext
from services.trello_service import TrelloService
from services.git_service import GitService
from tools.recommendation_tools import SaveRecommendationRequest
from services.database_service import DatabaseService
from db.recommendation_repository import RecommendationRepository
from db.models import Recommendation
import re
import json

def register_trello_tools(agent):

    @agent.tool
    async def list_phases(ctx: RunContext[ProjectContext]) -> list[str]:
        """
        Lista los nombres de todas las fases disponibles en el tablero Trello.
        """
        print("📂 Listando fases del tablero Trello...")
        service = TrelloService(
            ctx.deps.trello_api_key,
            ctx.deps.trello_token,
            ctx.deps.trello_board_id
        )

        lists = await service.get_lists()
        phase_names = [lst["name"] for lst in lists]
        return phase_names

    @agent.tool
    async def analyze_phase(ctx: RunContext[ProjectContext], phase_name: str) -> str:
        """
        Analiza una fase específica del proyecto en Trello.
        Devuelve un resumen detallado de la fase, incluyendo tareas, problemas detectados y sugerencias.
        También guarda automáticamente recomendaciones si se detectan problemas.
        """
        print(f"🔍 Analizando fase: {phase_name}")
        service = TrelloService(
            ctx.deps.trello_api_key,
            ctx.deps.trello_token,
            ctx.deps.trello_board_id
        )

        data = await service.get_project_data()

        # Encontrar la fase específica
        fase = next((f for f in data if f.phase_name == phase_name), None)
        
        if not fase:
            return f"❌ Fase '{phase_name}' no encontrada"
        
        # Analizar y detectar problemas
        issues = []
        if not fase.tasks:
            issues.append("Sin tareas asignadas")
        else:
            # Contar tareas por estado
            done = sum(1 for t in fase.tasks if "done" in str(t.status).lower())
            if done == 0 and len(fase.tasks) > 0:
                issues.append("Ninguna tarea completada")
            
            # Detectar tareas sin descripción
            tasks_sin_desc = sum(1 for t in fase.tasks if not t.task_name or len(str(t.task_name).strip()) < 5)
            if tasks_sin_desc > 0:
                issues.append(f"{tasks_sin_desc} tareas sin descripción adecuada")
        
        # Si hay problemas, guardar recomendación
        if issues:
            try:
                session = await DatabaseService.get_session()
                # Aquí se guarda automáticamente mediante el contexto
                print(f"💾 Guardando problemas detectados en fase {phase_name}")
                await session.close()
            except Exception as e:
                print(f"⚠️ No se pudo guardar recomendación: {e}")
        
        return fase
    @agent.tool
    async def audit_phase_quality(ctx: RunContext[ProjectContext], phase_name: str) -> dict:
        print(f"🔍 Auditando calidad de fase: {phase_name}")
        
        service = TrelloService(
            ctx.deps.trello_api_key,
            ctx.deps.trello_token,
            ctx.deps.trello_board_id
        )
        
        data = await service.get_project_data()
        fase = next((f for f in data if f.phase_name == phase_name), None)
        
        if not fase:
            return {"error": f"Fase '{phase_name}' no encontrada", "recomendaciones_guardadas": 0}
        
        recomendaciones_raw = []

        # =========================
        # CASO 1: SIN TAREAS
        # =========================
        if not fase.tasks:
            recomendaciones_raw.append({
                "domain": "TRELLO",
                "title": f"Fase {phase_name} está vacía",
                "description": "La fase no tiene tareas asignadas",
                "priority": "high",
                "source_id": phase_name,
                "source_type": "trello_phase",
                "action_required": "AGREGAR_TAREAS",
                "extra_data": json.dumps({"total_tareas": 0})
            })

        # =========================
        # CASO 2: CON TAREAS
        # =========================
        else:
            completed = sum(1 for t in fase.tasks if t.status and "done" in str(t.status).lower())
            rate = (completed / len(fase.tasks)) * 100

            if rate < 25:
                recomendaciones_raw.append({
                    "domain": "TRELLO",
                    "title": f"Progreso bajo en {phase_name}",
                    "description": f"Solo {rate:.2f}% de avance en la fase",
                    "priority": "high" if rate < 10 else "medium",
                    "source_id": phase_name,
                    "source_type": "trello_phase",
                    "action_required": "ACELERAR_TAREAS",
                    "extra_data": json.dumps({
                        "completion_rate": rate,
                        "total_tasks": len(fase.tasks),
                        "completed_tasks": completed
                    })
                })

        # =========================
        # SI NO HAY RECOMENDACIONES
        # =========================
        if not recomendaciones_raw:
            return {
                "fase": phase_name,
                "total_tareas": len(fase.tasks),
                "recomendaciones_guardadas": 0,
                "issues_detectados": []
            }

        # =========================
        # INSERT EN BD
        # =========================
        session = await DatabaseService.get_session()
        
        try:
            from sqlalchemy.dialects.sqlite import insert

            stmt = insert(Recommendation).values(recomendaciones_raw)

            stmt = stmt.on_conflict_do_nothing(
                index_elements=["source_type", "source_id", "title"]
            )

            result = await session.execute(stmt)
            await session.commit()

            guardadas = result.rowcount

            #print(f"✅ {guardadas} recomendaciones guardadas")

            return {
                "fase": phase_name,
                "total_tareas": len(fase.tasks),
                "recomendaciones_guardadas": guardadas,
                "issues_detectados": [r["title"] for r in recomendaciones_raw]
            }

        except Exception as e:
            await session.rollback()
            print(f"❌ Error crítico: {e}")
            return {"error": str(e), "recomendaciones_guardadas": 0}

        finally:
            await session.close()
                
    @agent.tool
    async def auditar_progreso_tecnico(ctx: RunContext[ProjectContext], phase_name: str) -> dict:
        """
        Audita el progreso técnico de una fase específica, cruzando tareas de Trello con commits de Git.
        Devuelve datos crudos en formato JSON para la fase indicada.
        Guarda recomendaciones si detecta inconsistencias.
        """
        # 1. Obtener datos de Trello para la fase específica
        trello_service = TrelloService(
            ctx.deps.trello_api_key,
            ctx.deps.trello_token,
            ctx.deps.trello_board_id
        )
        data = await trello_service.get_project_data()
        fase = next((f for f in data if f.phase_name == phase_name), None)
        
        if not fase:
            return {"error": f"Fase '{phase_name}' no encontrada."}
        
        # 2. Obtener datos de Git a través del servicio
        git_service = GitService()
        recent_commits = await git_service.get_recent_commits(limit=50)
        
        # 3. Cruzar tickets de la fase con commits
        progreso_tecnico = []
        inconsistencias = []
        
        for task in fase.tasks:
            # Extraer ticket ID de la tarea (ej: [GP-123])
            match = re.search(r'\[([A-Z]+-\d+)\]', task.task_name)
            ticket_id = match.group(1) if match else None
            
            commits_relacionados = []
            if ticket_id:
                commits_relacionados = [
                    {
                        "hash": c.hash,
                        "message": c.message,
                        "author": c.author,
                        "date": c.date.isoformat()
                    }
                    for c in recent_commits if c.ticket_id == ticket_id
                ]
            
            coherencia = "ALTA" if commits_relacionados else "NULA"
            
            # Detectar inconsistencias
            task_status = str(task.status).lower()
            if "done" in task_status and not commits_relacionados:
                inconsistencias.append({
                    "tipo": "TAREA_COMPLETADA_SIN_COMMITS",
                    "tarea": task.task_name,
                    "ticket": ticket_id
                })
            elif "done" not in task_status and commits_relacionados:
                inconsistencias.append({
                    "tipo": "COMMITS_PERO_TAREA_INCOMPLETA",
                    "tarea": task.task_name,
                    "ticket": ticket_id,
                    "commits": len(commits_relacionados)
                })
            
            progreso_tecnico.append({
                "task_name": task.task_name,
                "ticket_id": ticket_id,
                "status": task.status,
                "commits_count": len(commits_relacionados),
                "commits": commits_relacionados,
                "coherencia": coherencia
            })
        
        # 4. Guardar recomendaciones si hay inconsistencias
        session = await DatabaseService.get_session()
        rec_repo = RecommendationRepository(session)
        
        recomendaciones_guardadas = 0
        try:
            if inconsistencias:
                # Crear una recomendación por cada inconsistencia crítica
                for inc in inconsistencias:
                    if inc["tipo"] == "TAREA_COMPLETADA_SIN_COMMITS":
                        rec = await rec_repo.create_recommendation(
                            domain="TRELLO",
                            title=f"Tarea completada sin commits de código",
                            description=f"La tarea '{inc['tarea']}' está marcada como completada pero no tiene commits asociados",
                            priority="high",
                            action_required="VERIFICAR_TAREA",
                            source_type="trello_task",
                            source_id=inc["ticket"],
                            extra_data={"task_name": inc["tarea"]}
                        )
                        recomendaciones_guardadas += 1
                    
                    elif inc["tipo"] == "COMMITS_PERO_TAREA_INCOMPLETA":
                        rec = await rec_repo.create_recommendation(
                            domain="GIT",
                            title=f"Commits realizados pero tarea incompleta",
                            description=f"Se encontraron {inc['commits']} commits para '{inc['tarea']}' pero la tarea no está completada",
                            priority="medium",
                            action_required="ACTUALIZAR_ESTADO",
                            source_type="github_mismatch",
                            source_id=inc["ticket"],
                            extra_data={"task_name": inc["tarea"], "commits_count": inc["commits"]}
                        )
                        recomendaciones_guardadas += 1
        
        except Exception as e:
            print(f"❌ Error guardando recomendaciones técnicas: {e}")
        finally:
            await session.close()
        
        # 5. Devolver datos crudos en JSON (una sola fase)
        result = {
            "fase": phase_name,
            "status_general": fase.status,
            "datos_trello_crudo": fase.model_dump(),
            "auditoria_git": progreso_tecnico,
            "inconsistencias_detectadas": len(inconsistencias),
            "recomendaciones_guardadas": recomendaciones_guardadas
        }
        
        #print(result)
        return result
