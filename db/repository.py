from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timezone
from db.models import Action, FaseReport

class ActionRepository:
    """Repositorio para gestionar acciones en la base de datos"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_action(
        self,
        name: str,
        description: str | None = None,
        source: str | None = None,
        source_id: str | None = None,
        status: str = "pending"
    ) -> Action:
        """Crea una nueva acción"""
        action = Action(
            name=name,
            description=description,
            source=source,
            source_id=source_id,
            status=status,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        self.db.add(action)
        await self.db.commit()
        await self.db.refresh(action)
        return action
    
    async def get_action(self, action_id: int) -> Action | None:
        """Obtiene una acción por ID"""
        result = await self.db.execute(
            select(Action).where(Action.id == action_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all_actions(self, status: str | None = None) -> list[Action]:
        """Obtiene todas las acciones, opcionalmente filtradas por estado"""
        query = select(Action)
        if status:
            query = query.where(Action.status == status)
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def update_action_status(self, action_id: int, new_status: str) -> Action | None:
        """Actualiza el estado de una acción"""
        await self.db.execute(
            update(Action)
            .where(Action.id == action_id)
            .values(
                status=new_status,
                updated_at=datetime.now(timezone.utc)
            )
        )
        await self.db.commit()
        return await self.get_action(action_id)
    
    async def delete_action(self, action_id: int) -> bool:
        """Elimina una acción"""
        action = await self.get_action(action_id)
        if action:
            await self.db.delete(action)
            await self.db.commit()
            return True
        return False
    
    async def get_actions_by_source(self, source: str) -> list[Action]:
        """Obtiene acciones de una fuente específica"""
        result = await self.db.execute(
            select(Action).where(Action.source == source)
        )
        return result.scalars().all()


class FaseReportRepository:
    """Repositorio para gestionar reportes de fases en la base de datos"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_fase_report(
        self,
        fase_name: str,
        mensaje_formateado: str
    ) -> FaseReport:
        """Crea un nuevo reporte de fase"""
        report = FaseReport(
            fase_name=fase_name,
            mensaje_formateado=mensaje_formateado,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        self.db.add(report)
        await self.db.commit()
        await self.db.refresh(report)
        return report
    
    async def get_all_fase_reports(self) -> list[FaseReport]:
        """Obtiene todos los reportes de fases"""
        result = await self.db.execute(select(FaseReport))
        return result.scalars().all()
    
    async def delete_all_fase_reports(self) -> int:
        """Elimina todos los reportes de fases y retorna el número eliminado"""
        result = await self.db.execute(select(FaseReport))
        reports = result.scalars().all()
        count = len(reports)
        for report in reports:
            await self.db.delete(report)
        await self.db.commit()
        return count
