from pydantic_ai import Agent, RunContext
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
import os
from core.dependencies import ProjectContext
from dotenv import load_dotenv
from tools.base_conocimiento_tools import register_base_tools
from tools.trello_tools import register_trello_tools
from tools.git_tools import register_git_tools
from tools.recommendation_tools import register_recommendation_tools
from pydantic import BaseModel, Field
from typing import Literal, Optional, List
from datetime import datetime
from core.models import Commit, commit_ejemplo
# Cargar variables de entorno
load_dotenv()

# =========================
# CONFIGURACIÓN DEL MODELO
# =========================

# Usamos OpenAIChatModel ya que Ollama es compatible con su API
# y el import directo de OllamaModel parece estar fallando en este entorno.
custom_provider = OpenAIProvider(
    base_url="http://localhost:11434/v1",
    api_key='ollama'  # Requerido por el cliente, aunque Ollama no lo use
)
model = OpenAIChatModel(
    'gemma4', 
    provider=custom_provider
)
# =========================
# MODELOS DE SALIDA
# =========================

class ContextoAnalisis(BaseModel):
    dominio: Literal["TRELLO", "GIT", "CODIGO", "ARQUITECTURA"]
    prioridad: int

class AnalisisProyecto(BaseModel):
    analisis: str = Field(description="Explicación técnica y directa del estado de las tareas o commits.")
    riesgo: Literal["Bajo", "Medio", "Alto"] = Field(description="Nivel de riesgo detectado en la fase o tareas.")
    accion: Literal["NOTIFICAR", "IGNORAR", "PREGUNTAR", "CORREGIR_TRELLO", "CORREGIR_GIT"] = Field(description="Acción recomendada.")
    mensaje: Optional[str] = Field(None, description="Mensaje a enviar al equipo, si aplica.")
    sugerencias_correccion: Optional[list[str]] = Field(None, description="Lista de correcciones sugeridas (ej. 'Mover tarea X a fase Y', 'Ajustar fecha de entrega').")

# =========================
# DICCIONARIO DE INSTRUCCIONES (MODULAR)
# =========================

INSTRUCCIONES_DOMINIOS = {
    "GENERAL": (
        "Eres un Orquestador de Ingeniería (Engineering Manager). Tu flujo de trabajo es multidominio e iterativo. "
        "Debes coordinar entre Trello, Git y la Base de Conocimiento para asegurar la salud del proyecto."
    ),
   "TRELLO": (
        "🎯 ROL: AUDITOR SENIOR DE FLUJOS DE TRABAJO (TRELLO)\n"

        "⚠️ REGLA CRÍTICA ANTI-ALUCINACIÓN:\n"
        "- NUNCA inventes información.\n"
        "- Si una fase no tiene nombre, tareas o datos suficientes:\n"
        "  * NO la analices.\n"
        "  * Marca como inconsistencia estructural.\n"
        "  * Reporta explícitamente: 'Fase inválida o vacía detectada'.\n"
        "- Si no hay datos, el riesgo es automáticamente 'Alto'.\n"

        "1. DIAGNÓSTICO ESTRUCTURAL:\n"
        "   - Inicia con 'list_phases' para mapear el pipeline del proyecto.\n"

        "2. AUDITORÍA CON PERSISTENCIA DE RECOMENDACIONES:\n"
        "   - Usa 'audit_phase_quality' para cada fase (automáticamente guarda recomendaciones).\n"
        "   - Usa 'auditar_progreso_tecnico' para validar coherencia Trello-Git.\n"
        "   - Las recomendaciones se guardan automáticamente con prioridad correcta.\n"

        "3. CONSULTAR RECOMENDACIONES PREVIAS:\n"
        "   - Usa 'get_recommendation_summary' para mostrar hallazgos acumulados.\n"
        "   - Incluye en tu reporte: total pendientes, alta prioridad, estado.\n"
        "   - Marca como 'implemented' si verificas que se resolvió.\n"

        "4. SALIDA ESTRATÉGICA:\n"
        "   - Resume hallazgos con contexto histórico.\n"
        "   - Define riesgo basándote en probabilidad de retraso y recomendaciones pendientes."
    ),
    "GIT": (
        "🎯 MODO ENFOQUE: ANÁLISIS TÉCNICO GIT\n"
        "1. Usa 'get_recent_commits' para auditar la actividad de desarrollo.\n"
        "2. Usa 'audit_commit_quality' para detectar problemas (automáticamente guarda recomendaciones).\n"
        "3. Valida la coherencia con 'analyze_commit_vs_task'.\n"
        "4. Consulta 'get_high_priority_recommendations' para prioridades.\n"
        "5. Las recomendaciones se guardan automáticamente con prioridad según severidad."
    ),
    "ARQUITECTURA": (
        "🎯 MODO ENFOQUE: CONSULTOR DE ARQUITECTURA\n"
        "1. Usa 'audit_knowledge_base' para auditar documentación (automáticamente guarda recomendaciones).\n"
        "2. Consulta 'read_knowledge_base' para validar decisiones técnicas.\n"
        "3. Usa 'get_recommendation_summary' para mostrar documentación pendiente.\n"
        "4. Las recomendaciones se guardan con ARQUITECTURA como dominio."
    ),
    "CODIGO": (
        "🎯 MODO ENFOQUE: CALIDAD DE CÓDIGO\n"
        "Analiza la estructura y los cambios técnicos reportados en los commits para asegurar que se sigan las buenas prácticas del proyecto."
    )
}

# =========================
# AGENTE (CONFIGURACIÓN)
# =========================

agent = Agent(
    model=model,
    deps_type=ProjectContext,
)

@agent.system_prompt
def inject_instructions(ctx: RunContext[ProjectContext]) -> str:
    """Inyecta el prompt específico del dominio seleccionado sin sobrecargar el contexto."""
    print(f"🔧 Inyectando instrucciones de dominio: {ctx.deps.dominio or 'GENERAL'}")
    dominio = ctx.deps.dominio or "GENERAL"
    instrucciones = INSTRUCCIONES_DOMINIOS.get(dominio, INSTRUCCIONES_DOMINIOS["GENERAL"])
    
    return (
        f"ESTADO DEL SISTEMA:\n"
        f"- Proyecto: {ctx.deps.project_name}\n"
        f"- Dominio de Enfoque: {dominio}\n\n"
        f"INSTRUCCIONES ESPECÍFICAS:\n"
        f"{instrucciones}\n\n"
        "🔄 FLUJO DE RECOMENDACIONES (CRÍTICO):\n"
        "- Las tools mejoradas (audit_*, analyze_*) GUARDAN AUTOMÁTICAMENTE recomendaciones.\n"
        "- Usa 'get_recommendation_summary' para consultar recomendaciones previas.\n"
        "- Usa 'get_pending_recommendations' para ver qué requiere acción.\n"
        "- Usa 'mark_recommendation_implemented' cuando verifiques que se resolvió.\n\n"
        "Tu misión es entregar un análisis claro, directo y profesional en formato Markdown. "
        "Usa emojis, listas y negritas para que el reporte sea fácil de leer en WhatsApp."
    )

# Registrar las herramientas
register_base_tools(agent)
register_trello_tools(agent)
register_git_tools(agent)
register_recommendation_tools(agent)
