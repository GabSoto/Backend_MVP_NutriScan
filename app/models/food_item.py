import uuid
from sqlalchemy import Column, String, Float, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class FoodItem(Base):
    __tablename__ = "food_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    brand = Column(String(255), nullable=True)
    source = Column(String(50), default="custom")  # 'fatsecret' or 'custom'
    source_id = Column(String(255), nullable=True)  # External ID from FatSecret
    
    # Nutritional values per 100g
    cal_per_100g = Column(Float, nullable=False)
    prot_per_100g = Column(Float, nullable=False)
    carbs_per_100g = Column(Float, nullable=False)
    fat_per_100g = Column(Float, nullable=False)
    fiber_per_100g = Column(Float, default=0.0)
    sodium_per_100g = Column(Float, default=0.0)
    
    is_custom = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    meal_items = relationship("MealItem", back_populates="food_item")
