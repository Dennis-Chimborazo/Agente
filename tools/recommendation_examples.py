"""
Ejemplos de cómo usar las tools de recomendaciones
"""

# Ejemplo 1: Dentro de las tools del agente, guardar una recomendación
async def example_save_recommendation():
    """
    Ejemplo de cómo el agente puede guardar recomendaciones:
    
    # En una tool como trello_tools.py:
    
    @agent.tool
    async def audit_trello_phase(ctx: RunContext[ProjectContext], phase_name: str):
        # ... analizar la fase ...
        
        if riesgo_detectado:
            # Guardar recomendación para que sea persistida
            await save_recommendation(
                ctx=ctx,
                request=SaveRecommendationRequest(
                    title=f"Revisar {phase_name}",
                    description="Se detectaron inconsistencias en la fase",
                    priority="high",
                    action_required="REVISAR_TAREAS",
                    source_type="trello_phase",
                    source_id=phase_name,
                    extra_data={"issues": ["Falta descripción", "Fecha vencida"]}
                )
            )
    """
    pass


# Ejemplo 2: Consultar recomendaciones pendientes
async def example_get_pending():
    """
    Ejemplo de cómo el agente consulta recomendaciones pendientes:
    
    # En una tool del agente:
    
    @agent.tool
    async def get_action_items(ctx: RunContext[ProjectContext]):
        pending = await get_pending_recommendations(ctx)
        # pending ahora contiene todas las recomendaciones sin implementar
        for rec in pending:
            print(f"📋 {rec['title']} - Prioridad: {rec['priority']}")
    """
    pass


# Ejemplo 3: Resumen de recomendaciones en un informe
async def example_summary_in_report():
    """
    Ejemplo de cómo incluir un resumen en el análisis:
    
    # En una tool de auditoría:
    
    @agent.tool
    async def generate_audit_report(ctx: RunContext[ProjectContext]):
        summary = await get_recommendation_summary(ctx)
        
        reporte = f'''
        📊 RESUMEN DE RECOMENDACIONES
        ============================
        Dominio: {summary['domain']}
        Total Pendientes: {summary['total_pending']}
        Alta Prioridad: {summary['high_priority_count']}
        
        Por Prioridad:
        - Críticas: {summary['by_priority']['critical']}
        - Altas: {summary['by_priority']['high']}
        - Medias: {summary['by_priority']['medium']}
        - Bajas: {summary['by_priority']['low']}
        
        🚨 Prioridades Altas:
        '''
        
        for item in summary['high_priority_items']:
            reporte += f"- [{item['priority']}] {item['title']}\n"
        
        return reporte
    """
    pass
