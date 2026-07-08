from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from app.core.database import get_db
from app.modules.users.router import get_current_user_id
from app.modules.meals.schemas import MealCreate, MealResponse, DailySummary, MealHistoryResponse, HistoryDay
from app.modules.meals import service

router = APIRouter(prefix="/meals", tags=["Meals"])

@router.post(
    "",
    response_model=MealResponse,
    status_code=201,
    summary="Registrar comida",
    description=(
        "Registra una nueva comida con sus items alimenticios. "
        "Cada item debe referenciar un `food_item_id` existente. "
        "Se recalcula automaticamente el resumen diario del usuario."
    ),
    responses={
        201: {"description": "Comida registrada exitosamente"},
        401: {"description": "Token invalido o expirado"},
    },
)
def create_meal(
    request: MealCreate,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    meal = service.create_meal(db, user_id, request)
    items = [{
        "id": item.id,
        "food_item_id": item.food_item_id,
        "quantity_g": item.quantity_g,
        "calories": item.calories,
        "protein_g": item.protein_g,
        "carbs_g": item.carbs_g,
        "fat_g": item.fat_g,
    } for item in meal.items]
    return MealResponse(
        id=meal.id,
        name=meal.name,
        meal_date=meal.meal_date,
        meal_type=meal.meal_type,
        total_calories=meal.total_calories,
        total_protein_g=meal.total_protein_g,
        total_carbs_g=meal.total_carbs_g,
        total_fat_g=meal.total_fat_g,
        created_at=meal.created_at,
        items=items,
    )

@router.get(
    "/today",
    response_model=DailySummary,
    summary="Resumen nutricional de hoy",
    description=(
        "Retorna el resumen nutricional del dia actual: calorias, proteinas, "
        "carbohidratos y grasas consumidas vs. los objetivos configurados por el usuario. "
        "Incluye porcentaje de progreso y lista de comidas del dia."
    ),
    responses={
        200: {"description": "Resumen diario obtenido"},
        401: {"description": "Token invalido o expirado"},
    },
)
def get_today_summary(
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return service.get_today_summary(db, user_id)

@router.get(
    "/history",
    response_model=MealHistoryResponse,
    summary="Historial de comidas",
    description=(
        "Retorna el historial nutologico por dia en un rango de fechas. "
        "Cada dia incluye total de calorias, cantidad de comidas y si se cumplieron los objetivos."
    ),
    responses={
        200: {"description": "Historial obtenido exitosamente"},
        401: {"description": "Token invalido o expirado"},
    },
)
def get_history(
    from_date: date = Query(..., alias="from", description="Fecha inicio (YYYY-MM-DD)", examples=["2025-01-01"]),
    to_date: date = Query(..., alias="to", description="Fecha fin (YYYY-MM-DD)", examples=["2025-01-31"]),
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    days = service.get_history(db, user_id, from_date, to_date)
    return MealHistoryResponse(days=[HistoryDay(**d) for d in days])

@router.delete(
    "/{meal_id}",
    status_code=204,
    summary="Eliminar comida",
    description=(
        "Elimina una comida por su ID. Se eliminan en cascada todos los items asociados. "
        "Se recalcula el resumen diario del usuario."
    ),
    responses={
        204: {"description": "Comida eliminada exitosamente"},
        401: {"description": "Token invalido o expirado"},
        404: {"description": "Comida no encontrada"},
    },
)
def delete_meal(
    meal_id: str,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    service.delete_meal(db, user_id, meal_id)
