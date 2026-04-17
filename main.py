import os
import asyncio
import time
from dotenv import load_dotenv
load_dotenv()
import httpx
from httpx import ReadTimeout
from pydantic_ai import ModelHTTPError

from core.agent import agent
from core.dependencies import ProjectContext
from services.database_service import DatabaseService
from services.whatsapp_formatter import format_for_whatsapp
# 🔹 Cargar variables de entorno UNA sola vez

# 🔹 Variables
WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER")
WHATSAPP_API_URL = os.getenv("WHATSAPP_API_URL")
API_KEY_WHATSAAP = os.getenv("API_KEY_WHATSAAP")
API_KEY_TRELLO = os.getenv("API_KEY_TRELLO")
TOKEN_TRELLO = os.getenv("TOKEN_TRELLO")
BOARD_ID_TRELLO = os.getenv("BOARD_ID_TRELLO")

# 🔹 Validación crítica
if not WHATSAPP_API_URL:
    raise RuntimeError("Falta WHATSAPP_API_URL en .env")


# 🔹 Servicio WhatsApp (acción REAL)
async def enviar_whatsapp(numero: str, mensaje: str, api_key: str):
    """
    Envía un mensaje a WhatsApp con formateo automático.
    
    Aplica automáticamente el ciclo de formateo WhatsApp:
    - Convierte tablas a texto plano
    - Aplica negritas a títulos
    - Formatea código
    - Limpia exceso de saltos de línea
    
    Args:
        numero: Número de WhatsApp destino
        mensaje: Texto a enviar (será formateado automáticamente)
        api_key: API key de WhatsApp
    """
    if not numero:
        print("❌ Número no configurado")
        return
    
    # 🔄 CICLO DE FORMATEO (Aplicar siempre)
    print("🔄 Aplicando formateo WhatsApp...")
    mensaje_formateado = format_for_whatsapp(mensaje)
    
    headers = {
        "apikey": api_key,
        "Content-Type": "application/json",
    }
    payload = {
        "number": numero,
        "text": mensaje_formateado
    }

    timeout = httpx.Timeout(20.0, connect=5.0)
    max_attempts = 3

    for attempt in range(1, max_attempts + 1):
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(WHATSAPP_API_URL, json=payload, headers=headers)

            if response.status_code in (200, 201):
                print("✅ Mensaje enviado por WhatsApp")
                return

            print(f"❌ Error HTTP: {response.status_code} - {response.text}")
            if response.status_code >= 500 and attempt < max_attempts:
                await asyncio.sleep(2 ** attempt)
                continue
            return

        except ReadTimeout:
            print(f"❌ Timeout de lectura en WhatsApp (intento {attempt}/{max_attempts})")
            if attempt < max_attempts:
                await asyncio.sleep(1)
                continue
            return

        except httpx.HTTPError as e:
            print(f"❌ Error de conexión HTTP: {e}")
            return

        except Exception as e:
            print(f"❌ Error de conexión: {str(e)}")
            return


# 🔹 Parser simple
def parsear_respuesta(texto: str) -> dict:
    data = {}

    for linea in texto.split("\n"):
        if ":" in linea:
            clave, valor = linea.split(":", 1)
            data[clave.strip()] = valor.strip()

    return data


async def ejecutar_prueba_git():
    contexto = ProjectContext(
        whatsapp_webhook=WHATSAPP_API_URL,
        whatsapp_number=WHATSAPP_NUMBER,
        whatsapp_api_key=API_KEY_WHATSAAP,
        trello_api_key=API_KEY_TRELLO,
        trello_token=TOKEN_TRELLO,
        trello_board_id=BOARD_ID_TRELLO,
    )

    mensaje_commit = "fix: agregada lógica de base de datos directamente en el controlador de usuarios"
    if not mensaje_commit or not mensaje_commit.strip():
        print("⚠️ Aviso: No se detectó mensaje de commit. Iniciando auditoría general de Trello.")
        pregunta = "No hay un commit nuevo. Por favor, procede a auditar todas las fases de Trello una por una para verificar el estado del proyecto."
    else:
        pregunta = (
            f"Se ha recibido un nuevo commit: '{mensaje_commit}'. "
            "Analiza su impacto y audita el tablero Trello fase por fase."
        )

    print("🧠 Analizando commit y consultando Trello...")

    inicio = time.perf_counter()

    result = await agent.run(pregunta, deps=contexto)

    fin = time.perf_counter()

    print("\n--- RESPUESTA DEL AGENTE ---")
    print(result.output)
    print(f"\n⏱️ Tiempo: {fin - inicio:.2f} segundos")

    # 🔥 NUEVO CONTROL REAL DEL SISTEMA (Sin condicionales restrictivos)
    print("\n📲 Preparando reporte para WhatsApp...")
    
    # 1. Extraemos los datos estructurados (asumiendo que usas el output_type de Pydantic)
    try:
        analisis = result.output.analisis
        riesgo = result.output.riesgo
        accion = result.output.accion
        mensaje_agente = result.output.mensaje
        sugerencias = getattr(result.output, 'sugerencias_correccion', None)
        
        # 2. Construimos un mensaje formateado para WhatsApp (usando * para negritas)
        mensaje_whatsapp = f"🤖 *Reporte de Asistente de Proyecto*\n\n"
        mensaje_whatsapp += f"📊 *Análisis:* {analisis}\n"
        mensaje_whatsapp += f"⚠️ *Riesgo:* {riesgo}\n"
        mensaje_whatsapp += f"🎯 *Decisión del Agente:* {accion}\n"
        
        if mensaje_agente:
            mensaje_whatsapp += f"\n💬 *Mensaje:* {mensaje_agente}"
            
        if sugerencias:
            mensaje_whatsapp += f"\n💡 *Sugerencias:* \n"
            for sug in sugerencias:
                mensaje_whatsapp += f"- {sug}\n"
                
    except AttributeError:
        # Fallback de seguridad por si el output no es un objeto Pydantic
        # (Esto te salva si el modelo por alguna razón devuelve texto plano)
        mensaje_whatsapp = f"🤖 *Reporte de Asistente*\n\n{str(result.output)}"

    # 3. Enviamos SIEMPRE el mensaje, sin importar la 'accion'
    await enviar_whatsapp(
        contexto.whatsapp_number,
        mensaje_whatsapp,
        contexto.whatsapp_api_key
    )


async def ejecutar_prueba_analisis_trello():
    contexto = ProjectContext(
        whatsapp_webhook=WHATSAPP_API_URL,
        whatsapp_number=WHATSAPP_NUMBER,
        whatsapp_api_key=API_KEY_WHATSAAP,
        trello_api_key=API_KEY_TRELLO,
        trello_token=TOKEN_TRELLO,
        trello_board_id=BOARD_ID_TRELLO,
        dominio="TRELLO"
    )

    # Paso 1: Obtener todas las fases
    print("🧠 Obteniendo fases del tablero Trello...")
    max_retries = 3
    fases = []
    for attempt in range(max_retries):
        try:
            result_fases = await agent.run("Usa 'list_phases' para obtener todas las fases del tablero Trello", deps=contexto)
            # Parsear las fases del output
            fases_output = str(result_fases.output)
            import re
            fases = re.findall(r'Fase \d+: [^\n]+|Fase\d+: [^\n]+', fases_output)
            if not fases:
                fases = ["Fase 1: Planificacion y Análisis", "Fase 2: Diseño y Prototipo", "Fase3: Desarrollo e Implementación", "Fase4: Pruebas", "Fase 5: Implementación y seguimiento", "Fase 6: Documentación"]
            print(f"📂 Fases encontradas: {fases}")
            break  # Éxito
        except ModelHTTPError as e:
            if getattr(e, 'status_code', None) == 429:
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    print(f"❌ Error 429 obteniendo fases, reintentando en {wait_time}s (intento {attempt+1}/{max_retries})")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    print("❌ Error 429 persistente obteniendo fases, usando fases por defecto")
                    fases = ["Fase 1: Planificacion y Análisis", "Fase 2: Diseño y Prototipo", "Fase3: Desarrollo e Implementación", "Fase4: Pruebas", "Fase 5: Implementación y seguimiento", "Fase 6: Documentación"]
                    break
            else:
                print(f"❌ Error HTTP obteniendo fases: {e}")
                fases = ["Fase 1: Planificacion y Análisis", "Fase 2: Diseño y Prototipo", "Fase3: Desarrollo e Implementación", "Fase4: Pruebas", "Fase 5: Implementación y seguimiento", "Fase 6: Documentación"]
                break
        except Exception as e:
            print(f"❌ Error obteniendo fases: {e}")
            fases = ["Fase 1: Planificacion y Análisis", "Fase 2: Diseño y Prototipo", "Fase3: Desarrollo e Implementación", "Fase4: Pruebas", "Fase 5: Implementación y seguimiento", "Fase 6: Documentación"]
            break

    # Paso 2: Analizar cada fase por separado y guardar
    session = await DatabaseService.get_session()
    fase_repo = await DatabaseService.get_fase_report_repository(session)
    
    # Limpiar reportes anteriores
    await fase_repo.delete_all_fase_reports()
    
    for fase in fases:
        print(f"🔍 Analizando fase: {fase}")
        pregunta = (
            f"Analiza únicamente la fase '{fase}' del tablero Trello. "
            f"Usa las herramientas 'audit_phase_quality' y 'auditar_progreso_tecnico' para obtener datos detallados. "
            f"Proporciona un reporte detallado con hallazgos, riesgos y recomendaciones en formato Markdown, sin pedir más input al usuario."
        )
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                result = await agent.run(pregunta, deps=contexto)
                mensaje_formateado = format_for_whatsapp(str(result.output))
                await fase_repo.create_fase_report(fase, mensaje_formateado)
                print(f"💾 Reporte guardado para {fase}")
                break  # Éxito, salir del loop de reintento
            except ModelHTTPError as e:
                if getattr(e, 'status_code', None) == 429:
                    if attempt < max_retries - 1:
                        wait_time = 2 ** attempt  # Exponential backoff
                        print(f"❌ Error 429 en {fase}, reintentando en {wait_time}s (intento {attempt+1}/{max_retries})")
                        await asyncio.sleep(wait_time)
                        continue
                    else:
                        print(f"❌ Error 429 persistente en {fase}, guardando mensaje de error")
                        error_msg = format_for_whatsapp(f"Error 429 al analizar {fase}: Capacidad del servicio excedida.")
                        await fase_repo.create_fase_report(fase, error_msg)
                else:
                    print(f"❌ Error HTTP en {fase}: {e}")
                    error_msg = format_for_whatsapp(f"Error HTTP al analizar {fase}: {str(e)}")
                    await fase_repo.create_fase_report(fase, error_msg)
                    break
            except Exception as e:
                print(f"❌ Error analizando {fase}: {e}")
                error_msg = format_for_whatsapp(f"Error al analizar {fase}: {str(e)}")
                await fase_repo.create_fase_report(fase, error_msg)
                break
    
    await session.close()

    # Paso 3: Unir todos los reportes y enviar por WhatsApp
    print("📲 Preparando reporte completo...")
    session = await DatabaseService.get_session()
    fase_repo = await DatabaseService.get_fase_report_repository(session)
    reports = await fase_repo.get_all_fase_reports()
    await session.close()
    
    if not reports:
        mensaje_completo = "🤖 *Reporte de Asistente*\n\nNo se pudieron generar reportes de fases."
    else:
        partes = []
        for report in reports:
            partes.append(f"**{report.fase_name}**\n{report.mensaje_formateado}")
        mensaje_completo = "🤖 *Reporte Completo de Auditoría Trello*\n\n" + "\n\n---\n\n".join(partes)
    
    await enviar_whatsapp(
        contexto.whatsapp_number,
        mensaje_completo,
        contexto.whatsapp_api_key
    )
if __name__ == "__main__":
    async def main():
        # Inicializar la base de datos
        await DatabaseService.initialize()
        # Ejecutar la prueba
        await ejecutar_prueba_analisis_trello()
    
    asyncio.run(main())