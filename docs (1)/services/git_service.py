from typing import List, Optional
import re
from datetime import datetime
from core.models import Commit

class GitService:
    def __init__(self):
        # En una implementación real, aquí se inicializaría el acceso al repo o API
        pass

    async def get_recent_commits(self, limit: int = 10) -> List[Commit]:
        """
        Obtiene los commits recientes (simulado).
        """
        # Datos simulados que representan el estado real del repositorio
        commits = [
            Commit(
                hash="a1b2c3d4e5f6",
                message="Implementar funcionalidad de login [GP-123]",
                author="Juan Pérez",
                date=datetime(2023, 10, 1, 12, 0, 0),
                files_changed=["src/auth.py", "tests/test_auth.py"],
                ticket_id=self.extract_ticket_id("Implementar funcionalidad de login [GP-123]")
            ),
            Commit(
                hash="b2c3d4e5f6g7",
                message="Corregir bug en validación [GP-124]",
                author="María García",
                date=datetime(2023, 10, 2, 14, 30, 0),
                files_changed=["src/validation.py"],
                ticket_id=self.extract_ticket_id("Corregir bug en validación [GP-124]")
            ),
            Commit(
                hash="c3d4e5f6g7h8",
                message="Actualizar documentación de arquitectura [GP-125]",
                author="Carlos Ruiz",
                date=datetime(2023, 10, 3, 9, 15, 0),
                files_changed=["docs/architecture.md"],
                ticket_id=self.extract_ticket_id("Actualizar documentación de arquitectura [GP-125]")
            ),
        ]
        return commits[:limit]

    def extract_ticket_id(self, message: str) -> Optional[str]:
        """
        Extrae el ID del ticket del mensaje del commit usando regex.
        """
        match = re.search(r'\[([A-Z]+-\d+)\]', message)
        return match.group(1) if match else None
