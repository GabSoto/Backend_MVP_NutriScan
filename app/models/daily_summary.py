import uuid
from sqlalchemy import Column, String, Float, Integer, Boolean, Date, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class DailySummary(Base):
    __tablename__ = "daily_summaries"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    summary_date = Column(Date, nullable=False)
    
    total_calories = Column(Float, default=0.0)
    total_protein_g = Column(Float, default=0.0)
    total_carbs_g = Column(Float, default=0.0)
    total_fat_g = Column(Float, default=0.0)
    
    meals_count = Column(Integer, default=0)
    goal_met = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship
    user = relationship("User", back_populates="daily_summaries")

    # Enforce one daily summary per user per day
    __table_args__ = (
        UniqueConstraint("user_id", "summary_date", name="uq_user_daily_summary"),
    )
