# 🎯 Tools de Recomendaciones - Guía Completa

## Descripción General

Las tools de recomendaciones permiten que el agente **persista análisis y sugerencias** de acuerdo a su **dominio actual** (TRELLO, GIT, CODIGO, ARQUITECTURA, GENERAL).

Cada recomendación se clasifica por:
- **Dominio**: Modo en el que está operando el agente
- **Prioridad**: critical, high, medium, low
- **Estado**: pending, implemented, ignored
- **Fuente**: De dónde proviene la recomendación

## Tools Disponibles

### 1. `save_recommendation()`
**Guardar una recomendación**

Persistencia de análisis y sugerencias según el dominio actual del agente.

```python
from tools.recommendation_tools import SaveRecommendationRequest

await save_recommendation(
    ctx=ctx,
    request=SaveRecommendationRequest(
        title="Revaudir fases de Trello",
        description="Se detectaron 3 fases sin descripción",
        priority="high",  # low | medium | high | critical
        action_required="REVISAR_FASES",
        source_type="trello_phase",
        source_id="board-123",
        extra_data={
            "affected_phases": 3,
            "url": "https://trello.com/...",
            "timestamp": "2024-04-13T10:30:00Z"
        }
        }
    )
)
```

**Retorna:**
```python
{
    "id": 1,
    "domain": "TRELLO",  # Automático del contexto
    "title": "Revisar fases de Trello",
    "status": "pending",
    "message": "✅ Recomendación guardada con éxito (ID: 1)"
}
```

---

### 2. `get_pending_recommendations()`
**Obtener recomendaciones pendientes del dominio actual**

Útil para generar resúmenes de acciones pendientes.

```python
pending = await get_pending_recommendations(ctx)

# Resultado:
[
    {
        "id": 1,
        "title": "Revisar fases",
        "description": "Se detectaron inconsistencias",
        "priority": "high",
        "action_required": "REVISAR_FASES",
        "created_at": "2024-04-13T10:30:00Z"
    },
    # ...
]
```

---

### 3. `get_high_priority_recommendations()`
**Obtener recomendaciones de alta prioridad**

Crítico para identificar problemas urgentes.

```python
critical = await get_high_priority_recommendations(ctx)

# Solo retorna: priority = "high" o "critical"
# Ordenadas por importancia
```

---

### 4. `mark_recommendation_implemented()`
**Marcar una recomendación como implementada**

```python
result = await mark_recommendation_implemented(
    ctx=ctx,
    recommendation_id=1
)

# Resultado:
{
    "id": 1,
    "status": "implemented",
    "message": "✅ Recomendación marcada como implementada"
}
```

---

### 5. `get_recommendation_summary()`
**Obtener resumen de recomendaciones del dominio actual**

```python
summary = await get_recommendation_summary(ctx)

# Resultado:
{
    "domain": "TRELLO",
    "total_pending": 5,
    "high_priority_count": 2,
    "by_priority": {
        "critical": 1,
        "high": 1,
        "medium": 2,
        "low": 1
    },
    "high_priority_items": [
        {"id": 1, "title": "Revisar fases", "priority": "high"},
        # ...
    ]
}
```

---

## Casos de Uso

### Caso 1: Guardar hallazgos de auditoría TRELLO

```python
@agent.tool
async def audit_trello_board(ctx: RunContext[ProjectContext]):
    # ... análisis del tablero ...
    
    if issues_found:
        await save_recommendation(
            ctx=ctx,
            request=SaveRecommendationRequest(
                title=f"Problemas en fase '{phase}'",
                description=f"Detected {len(issues)} issues",
                priority="critical" if len(issues) > 5 else "high",
                action_required="REVISAR_Y_CORREGIR",
                source_type="trello_phase",
                source_id=phase,
                extra_data={
                    "issues": issues,
                    "board_id": ctx.deps.trello_board_id
                }
            )
        )
```

### Caso 2: Registrar problemas de seguridad de código

```python
@agent.tool
async def code_security_review(ctx: RunContext[ProjectContext]):
    # ... análisis de código ...
    
    for vulnerability in vulnerabilities:
        await save_recommendation(
            ctx=ctx,
            request=SaveRecommendationRequest(
                title=f"Vulnerabilidad: {vulnerability['type']}",
                description=vulnerability['description'],
                priority="critical",
                action_required="PARCHAR_CODIGO",
                source_type="code_vulnerability",
                source_id=vulnerability['file'],
                extra_data={
                    "severity": "critical",
                    "line": vulnerability['line'],
                    "cve": vulnerability.get('cve')
                }
            )
        )
```

### Caso 3: Generar informe de auditoría

```python
async def generate_audit_report(ctx: RunContext[ProjectContext]):
    summary = await get_recommendation_summary(ctx)
    
    report = f"""
    📊 AUDITORÍA DE {summary['domain']}
    {'='*40}
    
    Recomendaciones Pendientes: {summary['total_pending']}
    🚨 Alta Prioridad: {summary['high_priority_count']}
    
    **Por Prioridad:**
    - 🔴 Críticas: {summary['by_priority']['critical']}
    - 🟠 Altas: {summary['by_priority']['high']}
    - 🟡 Medias: {summary['by_priority']['medium']}
    - 🟢 Bajas: {summary['by_priority']['low']}
    
    **Acciones Inmediatas Requeridas:**
    """
    
    for item in summary['high_priority_items']:
        report += f"\n- [{item['priority']}] {item['title']}"
    
    return report
```

---

## Modelo de Datos

```python
class Recommendation:
    id: int                    # Primary Key
    domain: str                # GENERAL | TRELLO | GIT | CODIGO | ARQUITECTURA
    title: str                 # Título corto
    description: str           # Descripción detallada
    priority: str              # low | medium | high | critical
    status: str                # pending | implemented | ignored
    source_id: str | None      # ID del item relacionado
    source_type: str | None    # Tipo de fuente
    action_required: str | None # Acción recomendada
    extra_data: str              # JSON con datos adicionales
    created_at: datetime       # Timestamp UTC
    updated_at: datetime       # Timestamp UTC
```

---

## Prioridades y Significado

| Prioridad | Significado | Acción | Responsable |
|-----------|-------------|--------|------------|
| **critical** | Riesgo severo, acción inmediata | Resolver hoy | Engineering Manager |
| **high** | Riesgo importante, debe resolverse pronto | Planificar para sprint | Tech Lead |
| **medium** | Mejora recomendada | Incluir en backlog | Dev Team |
| **low** | Sugerencia opcional | Considerar para futuro | Backlog |

---

## Flujo de Trabajo Completo

```plaintext
1. ANÁLISIS
   └─> Agente analiza dominio (TRELLO/GIT/etc)

2. DESCUBRIMIENTO
   └─> Se detectan problemas/oportunidades

3. PERSISTENCIA (NEW)
   └─> save_recommendation() guarda hallazgo
       ├─ Automáticamente con dominio actual
       ├─ Clasificado por prioridad
       └─ Listo para auditoría posterior

4. SEGUIMIENTO
   └─> get_pending_recommendations()
       ├─ Consulta qué necesita acción
       ├─ Genera reportes
       └─ Prioriza trabajo

5. CIERRE
   └─> mark_recommendation_implemented()
       └─ Registra que se resolvió
```

---

## Pruebas

```bash
# Ejecutar pruebas de recomendaciones
python test_recommendations.py
```

---

## Integración en Agent Loop

El agente puede usar estas tools en cualquier momento:

```python
# En uma instrucción del agente
"Si detectas problemas, usa save_recommendation() para persistirlos.
Antes de generar un reporte, consulta get_recommendation_summary()
para incluir histórico de hallazgos."
```

