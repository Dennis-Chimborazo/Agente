# 🎯 Integración Completa: Tools + Recomendaciones

## Overview

El agente ahora cuenta con **tools mejoradas** que:
1. **Ejecutan análisis** profundos (Trello, Git, Arquitectura)
2. **Guardan automáticamente recomendaciones** en la base de datos
3. **Sustentan reportes** con histórico de hallazgos
4. **Priorizan problemas** por severidad y dominio

## Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                    AGENTE (Agent)                           │
│  - Lee prompt específico del dominio                        │
│  - Invoca tools mejoradas automáticamente                   │
│  - Consulta recomendaciones previas                         │
└────────────┬────────────────────────────────────────────────┘
             │
             ├─────────────────────────────────────────────────────┐
             │                                                     │
        ┌────▼─────────────┐  ┌──────────────────┐  ┌───────────┐
        │ TOOLS MEJORADAS  │  │ RECOMMENDATION   │  │ BD        │
        ├──────────────────┤  │ TOOLS            │  ├───────────┤
        │ audit_*          │  ├──────────────────┤  │ Action    │
        │ analyze_*        │▶ │ save_*           │▶ │           │
        │ auditar_*        │  │ get_*            │  │ Recommend │
        │                  │  │ mark_*           │  │ -ation    │
        └──────────────────┘  └──────────────────┘  └───────────┘
```

## Tools Disponibles por Dominio

### 🔴 TRELLO
```python
# Tool: analyze_phase()
# Analiza una fase, AUTOMÁTICAMENTE guarda recomendaciones si detecta:
# - Fase vacía
# - Progreso bajo
# - Tareas sin descripción

# Tool: audit_phase_quality()  [MEJORADA]
# Auditoría completa de una fase
# - Guarda recomendaciones por cada problema
# - Retorna conteo de recomendaciones guardadas

# Tool: auditar_progreso_tecnico()  [MEJORADA]
# Cruza Trello con Git, guarda recomendaciones si detecta:
# - Tarea completada sin commits
# - Commits pero tarea incompleta
```

### 🔵 GIT
```python
# Tool: analyze_commit_vs_task()  [MEJORADA]
# Si no hay commits para un ticket, GUARDA recomendación
# Evita false-negatives en desarrollo

# Tool: audit_commit_quality()  [MEJORADA + NUEVA]
# Audita calidad de commits recientes
# Guarda recomendaciones por:
# - Commits sin referencia de ticket
# - Mensajes muy cortos
# - Commits muy grandes (>10 archivos)
```

### 🟡 ARQUITECTURA
```python
# Tool: audit_knowledge_base()  [NUEVA]
# Audita documentación de arquitectura
# Guarda recomendaciones por:
# - Documentos faltantes (críticos)
# - Documentos incompletos
# - Documentos con errores de lectura
```

### 📚 RECOMENDACIONES
```python
# Consultar
get_recommendation_summary(ctx)       # Resumen por dominio
get_pending_recommendations(ctx)       # Todas las pendientes
get_high_priority_recommendations(ctx) # Solo críticas/altas

# Gestionar
save_recommendation(ctx, request)      # Guardar manualmente
mark_recommendation_implemented(rec_id) # Marcar como hecho
```

## Flujo de Uso Real

### Escenario: Auditoría TRELLO

```python
# El agente recibe el modo TRELLO
contexto = ProjectContext(dominio="TRELLO")

# 1. El agente lista fases
fases = await list_phases(ctx)

# 2. Para cada fase, ejecuta auditoría
for fase in fases:
    resultado = await audit_phase_quality(ctx, fase)
    # ✅ Las recomendaciones se guardan AUTOMÁTICAMENTE
    # ✅ resultado["recomendaciones_guardadas"] = 2
    
    # 3. Cruza con Git
    auditoria = await auditar_progreso_tecnico(ctx, fase)
    # ✅ Más recomendaciones guardadas automáticamente
    
# 4. Consulta recomendaciones acumuladas
summary = await get_recommendation_summary(ctx)
# {
#   "domain": "TRELLO",
#   "total_pending": 5,
#   "high_priority_count": 2,
#   "by_priority": {...}
# }

# 5. Genera reporte con histórico
print(f"Hallazgos: {summary['total_pending']} recomendaciones")
print(f"Críticos: {summary['high_priority_count']}")
```

## Prioridades Asignadas por Tool

| Tool | Problem Detected | Priority | Domain |
|------|------------------|----------|--------|
| `audit_phase_quality` | Fase vacía | HIGH | TRELLO |
| `audit_phase_quality` | Progreso < 25% | MEDIUM/HIGH | TRELLO |
| `auditar_progreso_tecnico` | Tarea completa sin commits | HIGH | TRELLO |
| `auditar_progreso_tecnico` | Commits pero incompleta | MEDIUM | GIT |
| `audit_commit_quality` | Commit sin ticket | MEDIUM | GIT |
| `audit_commit_quality` | Mensaje muy corto | LOW | GIT |
| `audit_commit_quality` | Commit grande | MEDIUM | GIT |
| `audit_knowledge_base` | Doc faltante crítica | HIGH | ARQUITECTURA |
| `audit_knowledge_base` | Doc incompleta | MEDIUM | ARQUITECTURA |

## Base de Datos: Estructura

```sql
CREATE TABLE recommendations (
    id INTEGER PRIMARY KEY,
    domain VARCHAR,              -- TRELLO, GIT, ARQUITECTURA, etc
    title VARCHAR,               -- Máx 200 chars
    description TEXT,            -- Descripción detallada
    priority VARCHAR,            -- critical, high, medium, low
    status VARCHAR,              -- pending, implemented, ignored
    source_id VARCHAR,           -- ID del item (fase, commit, doc)
    source_type VARCHAR,         -- Tipo de fuente
    action_required VARCHAR,     -- Acción específica a tomar
    extra_data TEXT,            -- JSON con contexto adicional
    created_at DATETIME,        -- UTC
    updated_at DATETIME         -- UTC
);
```

## Comandos de Prueba

```bash
# 1. Prueba la integración completa
python test_integration.py

# 2. Verifica que no hay errores de BD
python test_recommendations.py

# 3. Ejecuta el flujo completo del agente (cuando esté disponible)
python main.py
```

## Flujo Completo del Agente

```
1. Usuario invoca el agente con un dominio
   ↓
2. Agente recibe instrucciones específicas del dominio
   ↓
3. Agente invoca tools mejoradas (audit_*, analyze_*)
   ↓
4. Cada tool:
   - Ejecuta análisis
   - Detecta problemas
   - GUARDA recomendaciones automáticamente
   - Retorna resultados + conteo de recomendaciones guardadas
   ↓
5. Agente consulta recomendaciones acumuladas
   ↓
6. Agente genera reporte incluyendo:
   - Análisis actual
   - Recomendaciones del histórico
   - Prioridades por severidad
   - Acciones requeridas
   ↓
7. Reporte enviado a WhatsApp/usuario
```

## Ventajas de esta Integración

✅ **Auditoría Completa**: Cada ejecución deja un registro
✅ **Priorización**: Problemas ordenados por severidad
✅ **Historial**: Consulta qué se ha detectado antes
✅ **Seguimiento**: Marca items como implementados
✅ **Contexto**: Cada recomendación tiene metadata detallada
✅ **Automático**: No necesita intervención manual
✅ **Por Dominio**: Recomendaciones específicas por contexto

## Ejemplos de Recomendaciones Guardadas

### TRELLO
```
[HIGH] Fase "Backlog" está vacía
       La fase no tiene tareas asignadas
       → Acción: AGREGAR_TAREAS
       → metadata: {"total_tareas": 0}
```

### GIT
```
[MEDIUM] Commits realizados pero tarea incompleta
         Se encontraron 3 commits para GP-45 pero no completada
         → Acción: ACTUALIZAR_ESTADO
         → metadata: {"task": "GP-45", "commits": 3}
```

### ARQUITECTURA
```
[HIGH] Documento faltante: Especificación API
       El documento no se encuentra en base de conocimiento
       → Acción: CREAR_DOCUMENTO
       → metadata: {"doc": "especificacion_api"}
```

## Próximos Pasos

1. ✅ Tools mejoradas registradas
2. ✅ Sistema de recomendaciones integrado
3. ✅ Instrucciones del agente actualizadas
4. 🔜 Ejecutar pruebas con el agente real
5. 🔜 Integrar con WhatsApp para reportes

## Monitoreo

Para monitorear qué se está guardando:

```python
# Ver todo lo guardado en última ejecución
session = await DatabaseService.get_session()
repo = RecommendationRepository(session)

# Por dominio
trello_recs = await repo.get_recommendations_by_domain("TRELLO")

# Por prioridad
urgent = await repo.get_all_pending_high_priority()

# Verificar progreso
summary = await repo.get_pending_recommendations("TRELLO")
print(f"Pendientes: {len(summary)}")
```
