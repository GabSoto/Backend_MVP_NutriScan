import uuid
from sqlalchemy import Column, String, Float, Date, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    birth_date = Column(Date, nullable=True)
    gender = Column(String(50), nullable=True)
    height_cm = Column(Float, nullable=True)
    weight_kg = Column(Float, nullable=True)
    
    # Nutrition goals
    goal_calories = Column(Float, nullable=True)
    goal_protein_g = Column(Float, nullable=True)
    goal_carbs_g = Column(Float, nullable=True)
    goal_fat_g = Column(Float, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    meals = relationship("Meal", back_populates="user", cascade="all, delete-orphan")
    food_analyses = relationship("FoodAnalysis", back_populates="user")
    daily_summaries = relationship("DailySummary", back_populates="user", cascade="all, delete-orphan")
