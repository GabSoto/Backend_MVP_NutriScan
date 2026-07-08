from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.users.router import get_current_user_id
from app.modules.food.schemas import AnalyzeRequest, FoodResult, FoodSearchResponse, FoodSearchResult
from app.modules.food import analyzer

router = APIRouter(prefix="/food", tags=["Food"])

@router.post(
    "/analyze",
    response_model=FoodResult,
    summary="Analizar foto de alimento",
    description=(
        "Envia una imagen en base64 de un plato de comida. La IA (Google Gemini) "
        "detecta los ingredientes, estima la porcion y calcula la informacion nutricional. "
        "Los datos se enriquecen con FatSecret si se encuentran coincidencias."
    ),
    responses={
        200: {"description": "Analisis completado exitosamente"},
        400: {"description": "Imagen invalida o no se detectaron alimentos"},
        401: {"description": "Token invalido o expirado"},
    },
)
def analyze_food(
    request: AnalyzeRequest,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return analyzer.analyze_food_image(db, user_id, request)

@router.get(
    "/search",
    response_model=FoodSearchResponse,
    summary="Buscar alimento",
    description=(
        "Busca alimentos por nombre en la base de datos local y en FatSecret. "
        "Retorna informacion nutricional por cada 100g."
    ),
    responses={
        200: {"description": "Resultados de busqueda"},
        401: {"description": "Token invalido o expirado"},
    },
)
def search_food(
    q: str = Query(..., description="Nombre del alimento a buscar", examples=["pollo"]),
    limit: int = Query(5, ge=1, le=20, description="Cantidad maxima de resultados"),
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    results = analyzer.search_food_items(db, q, limit)
    return FoodSearchResponse(results=[FoodSearchResult(**r) for r in results])
