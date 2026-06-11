from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional

class MealItemCreate(BaseModel):
    food_item_id: str
    quantity_g: float

class MealCreate(BaseModel):
    name: str
    meal_date: date
    meal_type: str
    analysis_id: Optional[str] = None
    items: list[MealItemCreate]

class MealItemResponse(BaseModel):
    id: str
    food_item_id: str
    food_name: Optional[str] = None
    quantity_g: float
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float

    class Config:
        from_attributes = True

class MealResponse(BaseModel):
    id: str
    name: str
    meal_date: date
    meal_type: str
    total_calories: float
    total_protein_g: float
    total_carbs_g: float
    total_fat_g: float
    created_at: datetime
    items: list[MealItemResponse] = []

    class Config:
        from_attributes = True

class DailyGoals(BaseModel):
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None

class DailyProgress(BaseModel):
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None

class DailySummary(BaseModel):
    date: date
    consumed: dict
    goals: DailyGoals
    progress_pct: DailyProgress
    meals_count: int
    goal_met: bool
    meals: list[MealResponse] = []

class HistoryDay(BaseModel):
    date: date
    total_calories: float
    meals_count: int
    goal_met: bool

class MealHistoryResponse(BaseModel):
    days: list[HistoryDay]
