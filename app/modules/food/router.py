from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.users.router import get_current_user_id
from app.modules.food.schemas import AnalyzeRequest, FoodResult, FoodSearchResponse, FoodSearchResult
from app.modules.food import analyzer

router = APIRouter(prefix="/food", tags=["Análisis de Alimentos"])

@router.post("/analyze", response_model=FoodResult)
def analyze_food(
    request: AnalyzeRequest,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return analyzer.analyze_food_image(db, user_id, request)

@router.get("/search", response_model=FoodSearchResponse)
def search_food(
    q: str = Query(..., description="Nombre del alimento a buscar"),
    limit: int = Query(5, ge=1, le=20),
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    results = analyzer.search_food_items(db, q, limit)
    return FoodSearchResponse(results=[FoodSearchResult(**r) for r in results])
