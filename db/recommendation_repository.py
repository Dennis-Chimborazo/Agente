from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime, timezone
import json
from db.models import Recommendation

class RecommendationRepository:
    """Repositorio para gestionar recomendaciones en la base de datos"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def find_duplicate_recommendation(
        self,
        domain: str,
        title: str,
        description: str,
        source_id: str | None = None,
        source_type: str | None = None,
        action_required: str | None = None
    ) -> Recommendation | None:
        """Busca una recomendación igual ya existente en estado pending."""
        query = select(Recommendation).where(
            Recommendation.domain == domain,
            Recommendation.title == title,
            Recommendation.description == description,
            Recommendation.source_id == source_id,
            Recommendation.source_type == source_type,
            Recommendation.action_required == action_required,
            Recommendation.status == "pending"
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create_recommendation(
        self,
        domain: str,
        title: str,
        description: str,
        priority: str = "medium",
        source_id: str | None = None,
        source_type: str | None = None,
        action_required: str | None = None,
        extra_data: dict | None = None
    ) -> Recommendation:
        """Crea una nueva recomendación si no existe un duplicado pendiente."""
        existing = await self.find_duplicate_recommendation(
            domain=domain,
            title=title,
            description=description,
            source_id=source_id,
            source_type=source_type,
            action_required=action_required
        )
        if existing:
            return existing

        recommendation = Recommendation(
            domain=domain,
            title=title,
            description=description,
            priority=priority,
            source_id=source_id,
            source_type=source_type,
            action_required=action_required,
            extra_data=json.dumps(extra_data) if extra_data else None,
            status="pending",
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        self.db.add(recommendation)
        await self.db.commit()
        await self.db.refresh(recommendation)
        return recommendation
    
    async def get_recommendation(self, rec_id: int) -> Recommendation | None:
        """Obtiene una recomendación por ID"""
        result = await self.db.execute(
            select(Recommendation).where(Recommendation.id == rec_id)
        )
        return result.scalar_one_or_none()
    
    async def get_recommendations_by_domain(
        self,
        domain: str,
        status: str | None = None
    ) -> list[Recommendation]:
        """Obtiene recomendaciones por dominio"""
        query = select(Recommendation).where(Recommendation.domain == domain)
        if status:
            query = query.where(Recommendation.status == status)
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_pending_recommendations(self, domain: str | None = None) -> list[Recommendation]:
        """Obtiene todas las recomendaciones pendientes"""
        query = select(Recommendation).where(Recommendation.status == "pending")
        if domain:
            query = query.where(Recommendation.domain == domain)
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_high_priority_recommendations(self, domain: str | None = None) -> list[Recommendation]:
        """Obtiene recomendaciones de alta prioridad"""
        query = select(Recommendation).where(
            Recommendation.priority.in_(["high", "critical"])
        )
        if domain:
            query = query.where(Recommendation.domain == domain)
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def update_recommendation_status(
        self,
        rec_id: int,
        new_status: str
    ) -> Recommendation | None:
        """Actualiza el estado de una recomendación"""
        await self.db.execute(
            update(Recommendation)
            .where(Recommendation.id == rec_id)
            .values(
                status=new_status,
                updated_at=datetime.now(timezone.utc)
            )
        )
        await self.db.commit()
        return await self.get_recommendation(rec_id)
    
    async def delete_recommendation(self, rec_id: int) -> bool:
        """Elimina una recomendación"""
        recommendation = await self.get_recommendation(rec_id)
        if recommendation:
            await self.db.delete(recommendation)
            await self.db.commit()
            return True
        return False
    
    async def get_all_pending_high_priority(self) -> list[Recommendation]:
        """Obtiene todas las recomendaciones pendientes de alta prioridad"""
        result = await self.db.execute(
            select(Recommendation).where(
                Recommendation.status == "pending",
                Recommendation.priority.in_(["high", "critical"])
            )
        )
        return result.scalars().all()
