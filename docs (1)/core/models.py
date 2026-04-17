from pydantic import BaseModel, Field
from typing import Literal, Optional, List
from datetime import datetime

class Commit(BaseModel):
    hash: str = Field(description="Hash único del commit.")
    message: str = Field(description="Mensaje del commit.")
    author: str = Field(description="Autor del commit.")
    date: datetime = Field(description="Fecha y hora del commit.")
    files_changed: List[str] = Field(description="Lista de archivos modificados.")
    ticket_id: Optional[str] = Field(None, description="ID del ticket relacionado, extraído del mensaje (ej. GP-123).")

# Ejemplo de commit hardcodeado para definir la estructura esperada
commit_ejemplo = Commit(
    hash="a1b2c3d4e5f6",
    message="Implementar funcionalidad de login [GP-123]",
    author="Juan Pérez",
    date=datetime(2023, 10, 1, 12, 0, 0),
    files_changed=["src/auth.py", "tests/test_auth.py"],
    ticket_id="GP-123"
)