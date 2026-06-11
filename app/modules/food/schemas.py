from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class NutritionDetail(BaseModel):
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: float = 0.0
    sodium_mg: float = 0.0

class AnalyzeRequest(BaseModel):
    image_base64: str
    meal_type: str = "lunch"

class FoodResult(BaseModel):
    analysis_id: str
    dish_name: str
    confidence_score: float
    low_confidence: bool = False
    detected_ingredients: list[str]
    portion_estimated_g: float
    nutrition: NutritionDetail
    processing_ms: int

class FoodSearchResult(BaseModel):
    food_item_id: str
    name: str
    brand: Optional[str] = None
    source: str
    calories_per_100g: float
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float

class FoodSearchResponse(BaseModel):
    results: list[FoodSearchResult]

class IngredientInfo(BaseModel):
    name: str
    portion_g: float
    food_item_id: Optional[str] = None
    calories: float = 0.0
    protein_g: float = 0.0
    carbs_g: float = 0.0
    fat_g: float = 0.0

class GeminiResponse(BaseModel):
    dish_name: str
    ingredients: list[str]
    portion_estimated_g: float
    confidence_score: float
