import os
import asyncio
import time
from dotenv import load_dotenv
load_dotenv()
import httpx

from core.agent import agent
from core.dependencies import ProjectContext
from services.database_service import DatabaseService
# 🔹 Cargar variables de entorno UNA sola vez

# 🔹 Variables
WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER")
WHATSAPP_API_URL = os.getenv("WHATSAPP_API_URL")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL")
API_KEY_WHATSAAP = os.getenv("API_KEY_WHATSAAP")
API_KEY_TRELLO = os.getenv("API_KEY_TRELLO")
TOKEN_TRELLO = os.getenv("TOKEN_TRELLO")
BOARD_ID_TRELLO = os.getenv("BOARD_ID_TRELLO")

# 🔹 Validación crítica
if not OLLAMA_BASE_URL:
    raise RuntimeError("Falta OLLAMA_BASE_URL en .env")

if not WHATSAPP_API_URL:
    raise RuntimeError("Falta WHATSAPP_API_URL en .env")


# 🔹 Servicio WhatsApp (acción REAL)
async def enviar_whatsapp(numero: str, mensaje: str,api_key:str):
    if not numero:
        print("❌ Número no configurado")
        return
    headers = {
        "apikey": api_key,
        "Content-Type": "application/json",
    }
    payload = {
        "number": numero,
        "text": mensaje
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(WHATSAPP_API_URL, json=payload,headers=headers)

        if response.status_code in (200, 201):
            print("✅ Mensaje enviado por WhatsApp")
        else:
            print(f"❌ Error HTTP: {response.status_code}")

    except Exception as e:
        print(f"❌ Error de conexión: {str(e)}")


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

    pregunta = (
        "Ejecuta una auditoría completa del tablero Trello.\n"
        "1. Obtén todas las fases.\n"
        "2. Analiza cada fase individualmente.\n"
        "3. Detecta riesgos, inconsistencias y problemas estructurales.\n"
        "4. Propón acciones correctivas claras.\n"
    )

    print("🧠 Analizando el tablero Trello con el agente...")

    inicio = time.perf_counter()

    result = await agent.run(pregunta, deps=contexto)

    fin = time.perf_counter()

    #print("\n--- RESPUESTA DEL AGENTE ---")
    mensaje_whatsapp=result.output
    print(mensaje_whatsapp)
    #print(result.output)
    minutos = (fin - inicio) / 60
    print(f"\n⏱️ Tiempo: {minutos:.2f} minutos")

    # Opcional: Enviar por WhatsApp si es necesario
    # await enviar_whatsapp(...)  # Comentar o descomentar según necesidad
    await enviar_whatsapp(
        contexto.whatsapp_number,
        mensaje_whatsapp,
        contexto.whatsapp_api_key
    )
if __name__ == "__main__":
    async def main():
        # Inicializar la base de datos
        await DatabaseService.initialize()
        # Ejecutar la prueba
        await ejecutar_prueba_analisis_trello()
    
    asyncio.run(main())