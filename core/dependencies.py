from dataclasses import dataclass
from typing import Literal

@dataclass
class ProjectContext:
    kb_path: str = "./base__conocimiento_db"
    project_name: str = "GestionPlus - Asistente de Gestión"
    dominio: Literal["GENERAL", "TRELLO", "GIT", "CODIGO", "ARQUITECTURA"] = "GENERAL"

    # 🔹 Integraciones externas
    whatsapp_webhook: str | None = None
    whatsapp_number: str | None = None
    whatsapp_api_key: str | None = None
    trello_api_key: str | None = None
    trello_token: str | None = None
    trello_board_id: str | None = None