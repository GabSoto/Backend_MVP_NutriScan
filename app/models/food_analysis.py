import uuid
from sqlalchemy import Column, String, Float, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class FoodAnalysis(Base):
    __tablename__ = "food_analyses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    meal_item_id = Column(String(36), nullable=True) # Optional link to meal item
    image_url = Column(String(1000), nullable=True)
    ai_model = Column(String(100), default="gemini-1.5-flash")
    detected_foods = Column(String(2000), nullable=True) # Stored as JSON string or comma separated
    confidence = Column(Float, nullable=True)
    processing_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="food_analyses")
