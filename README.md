# 🤖 Agente de seguimiento de proyectos

**Audita el avance en Trello, contrástalo con la actividad de Git y recibe un informe por WhatsApp.**

`Python` · `Pydantic AI` · `Mistral` · `SQLite`

[Qué hace](#-qué-hace) · [Cómo funciona](#-cómo-funciona) · [Puesta en marcha](#-puesta-en-marcha) · [Documentación](#-documentación)

## 🔍 Qué hace

| Área | Qué revisa |
| --- | --- |
| 📋 **Trello** | Avance por fase, calidad de las tarjetas y tareas sin descripción. |
| 🔗 **Git** | Referencias a tareas en los commits y coherencia entre las tarjetas completadas y la actividad del repositorio. |
| 📚 **Arquitectura** | Documentos del proyecto y posibles faltantes en la base de conocimiento. |
| 💾 **Recomendaciones** | Hallazgos que se pueden consultar por dominio, prioridad y estado. |
| 📲 **WhatsApp** | Un informe consolidado con los hallazgos, riesgos y recomendaciones de cada fase auditada. |

## ⚙️ Cómo funciona

```mermaid
flowchart LR
    T["Tablero de Trello"] --> A["Auditoría por fase"]
    G["Actividad de Git"] --> A
    A --> D[("Reportes en SQLite")]
    D --> W["Informe por WhatsApp"]
```

<details>
<summary><strong>Ver un ejemplo de auditoría</strong></summary>

Una tarjeta aparece como completada en Trello. El agente busca commits asociados a esa tarea. Si no encuentra referencias, puede registrar una recomendación para revisar la trazabilidad e incluir el hallazgo en el informe de la fase.

</details>

## 🚀 Puesta en marcha

1. Desde la raíz del repositorio, prepara el entorno de Python e instala las dependencias.

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

2. Configura el acceso a Mistral, Trello y al proveedor de WhatsApp mediante variables de entorno o un archivo local `.env`.

   <details>
   <summary><strong>Ver variables de configuración</strong></summary>

   | Variable | Valor esperado |
   | --- | --- |
   | `MISTRAL_API_KEY` | Clave de la API de Mistral. |
   | `API_KEY_TRELLO` | Clave de la API de Trello. |
   | `TOKEN_TRELLO` | Token de Trello con acceso al tablero. |
   | `BOARD_ID_TRELLO` | Identificador del tablero que se va a auditar. |
   | `WHATSAPP_API_URL` | URL del endpoint de envío del proveedor. |
   | `API_KEY_WHATSAAP` | Clave del proveedor de WhatsApp. |
   | `WHATSAPP_NUMBER` | Número de destino en el formato que espera el proveedor. |

   </details>

3. Ejecuta la auditoría. El flujo inicializa la base de datos local y envía el informe al número configurado.

   ```bash
   python main.py
   ```

## 📖 Documentación

| Recurso | Contenido |
| --- | --- |
| [Guía de integración](docs/INTEGRATION_GUIDE.md) | Herramientas de auditoría y flujo de análisis. |
| [Gestión de recomendaciones](docs/RECOMMENDATIONS.md) | Registro, consulta y seguimiento de hallazgos. |
| [Formato para WhatsApp](docs/WHATSAPP_FORMATTER.md) | Adaptación de los reportes al formato de mensajería. |
| [Base de datos](db/README.md) | Persistencia local y ejemplos de uso. |
| [Base de conocimiento](base__conocimiento_db/) | Visión, arquitectura y requisitos del proyecto. |

[↑ Volver al inicio](#-agente-de-seguimiento-de-proyectos)
