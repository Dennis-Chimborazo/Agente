from sqlalchemy.orm import declarative_base
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, UniqueConstraint
Base = declarative_base()

class Action(Base):
    __tablename__ = "actions"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    source = Column(String)  # trello | github | kb
    source_id = Column(String)
    status = Column(String, default="pending")  # pending | done | ignored
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    def __repr__(self) -> str:
        return (
            f"<Action(id={self.id}, name='{self.name}', source='{self.source}', "
            f"status='{self.status}', created_at={self.created_at})>"
        )


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True)
    domain = Column(String, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    priority = Column(String, default="medium")
    status = Column(String, default="pending")
    source_id = Column(String)
    source_type = Column(String)
    action_required = Column(String)
    extra_data = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        UniqueConstraint('source_type', 'source_id', 'title', name='uq_recommendation_source'),
    )


class FaseReport(Base):
    __tablename__ = "fase_reports"

    id = Column(Integer, primary_key=True)
    fase_name = Column(String, nullable=False)
    mensaje_formateado = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def __repr__(self) -> str:
        return f"<FaseReport(id={self.id}, fase_name='{self.fase_name}', created_at={self.created_at})>"