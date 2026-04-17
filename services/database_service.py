from db.conection import SessionLocal, init_db
from db.repository import ActionRepository, FaseReportRepository
from db.recommendation_repository import RecommendationRepository
from sqlalchemy.ext.asyncio import AsyncSession

class DatabaseService:
    """Servicio para gestionar la base de datos"""
    
    @staticmethod
    async def initialize():
        """Inicializa la base de datos"""
        await init_db()
        print("✅ Base de datos inicializada correctamente")
    
    @staticmethod
    async def get_session() -> AsyncSession:
        """Obtiene una nueva sesión de base de datos"""
        return SessionLocal()
    
    @staticmethod
    async def get_action_repository(session: AsyncSession) -> ActionRepository:
        """Obtiene el repositorio de acciones"""
        return ActionRepository(session)
    
    @staticmethod
    async def get_recommendation_repository(session: AsyncSession) -> RecommendationRepository:
        """Obtiene el repositorio de recomendaciones"""
        return RecommendationRepository(session)
    
    @staticmethod
    async def get_fase_report_repository(session: AsyncSession) -> FaseReportRepository:
        """Obtiene el repositorio de reportes de fases"""
        return FaseReportRepository(session)
