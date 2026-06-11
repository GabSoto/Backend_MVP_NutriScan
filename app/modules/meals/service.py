from datetime import date, datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
from app.models.meal import Meal, MealItem
from app.models.food_item import FoodItem
from app.models.daily_summary import DailySummary
from app.models.user import User
from app.modules.meals.schemas import MealCreate

VALID_MEAL_TYPES = {"breakfast", "lunch", "dinner", "snack"}

def create_meal(db: Session, user_id: str, request: MealCreate) -> Meal:
    if request.meal_type not in VALID_MEAL_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"meal_type debe ser uno de: {', '.join(VALID_MEAL_TYPES)}"
        )

    meal = Meal(
        user_id=user_id,
        name=request.name,
        meal_date=request.meal_date,
        meal_type=request.meal_type,
    )
    db.add(meal)
    db.flush()

    total_calories = 0.0
    total_protein = 0.0
    total_carbs = 0.0
    total_fat = 0.0

    for item_data in request.items:
        food_item = db.query(FoodItem).filter(FoodItem.id == item_data.food_item_id).first()
        if not food_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"FoodItem {item_data.food_item_id} no encontrado"
            )

        factor = item_data.quantity_g / 100.0
        item_calories = food_item.cal_per_100g * factor
        item_protein = food_item.prot_per_100g * factor
        item_carbs = food_item.carbs_per_100g * factor
        item_fat = food_item.fat_per_100g * factor

        meal_item = MealItem(
            meal_id=meal.id,
            food_item_id=item_data.food_item_id,
            quantity_g=item_data.quantity_g,
            calories=item_calories,
            protein_g=item_protein,
            carbs_g=item_carbs,
            fat_g=item_fat,
        )
        db.add(meal_item)

        total_calories += item_calories
        total_protein += item_protein
        total_carbs += item_carbs
        total_fat += item_fat

    meal.total_calories = total_calories
    meal.total_protein_g = total_protein
    meal.total_carbs_g = total_carbs
    meal.total_fat_g = total_fat

    db.commit()
    db.refresh(meal)

    _update_daily_summary(db, user_id, request.meal_date)

    return meal

def _update_daily_summary(db: Session, user_id: str, summary_date: date):
    totals = db.query(
        func.sum(Meal.total_calories).label("total_calories"),
        func.sum(Meal.total_protein_g).label("total_protein"),
        func.sum(Meal.total_carbs_g).label("total_carbs"),
        func.sum(Meal.total_fat_g).label("total_fat"),
        func.count(Meal.id).label("meals_count"),
    ).filter(
        Meal.user_id == user_id,
        Meal.meal_date == summary_date
    ).first()

    total_calories = totals.total_calories or 0.0
    total_protein = totals.total_protein or 0.0
    total_carbs = totals.total_carbs or 0.0
    total_fat = totals.total_fat or 0.0
    meals_count = totals.meals_count or 0

    existing = db.query(DailySummary).filter(
        DailySummary.user_id == user_id,
        DailySummary.summary_date == summary_date
    ).first()

    user = db.query(User).filter(User.id == user_id).first()
    goals_exist = all([
        user and user.goal_calories,
        user.goal_protein_g,
        user.goal_carbs_g,
        user.goal_fat_g,
    ])

    goal_met = False
    if goals_exist:
        cal_pct = (total_calories / user.goal_calories) * 100 if user.goal_calories else 0
        prot_pct = (total_protein / user.goal_protein_g) * 100 if user.goal_protein_g else 0
        carbs_pct = (total_carbs / user.goal_carbs_g) * 100 if user.goal_carbs_g else 0
        fat_pct = (total_fat / user.goal_fat_g) * 100 if user.goal_fat_g else 0
        goal_met = all(90 <= pct <= 110 for pct in [cal_pct, prot_pct, carbs_pct, fat_pct])

    if existing:
        existing.total_calories = total_calories
        existing.total_protein_g = total_protein
        existing.total_carbs_g = total_carbs
        existing.total_fat_g = total_fat
        existing.meals_count = meals_count
        existing.goal_met = goal_met
    else:
        summary = DailySummary(
            user_id=user_id,
            summary_date=summary_date,
            total_calories=total_calories,
            total_protein_g=total_protein,
            total_carbs_g=total_carbs,
            total_fat_g=total_fat,
            meals_count=meals_count,
            goal_met=goal_met,
        )
        db.add(summary)

    db.commit()

def get_today_summary(db: Session, user_id: str) -> dict:
    today = date.today()
    summary = db.query(DailySummary).filter(
        DailySummary.user_id == user_id,
        DailySummary.summary_date == today
    ).first()

    user = db.query(User).filter(User.id == user_id).first()

    meals = db.query(Meal).filter(
        Meal.user_id == user_id,
        Meal.meal_date == today
    ).order_by(Meal.created_at).all()

    goals = {
        "calories": user.goal_calories if user else None,
        "protein_g": user.goal_protein_g if user else None,
        "carbs_g": user.goal_carbs_g if user else None,
        "fat_g": user.goal_fat_g if user else None,
    }

    consumed = {
        "calories": summary.total_calories if summary else 0,
        "protein_g": summary.total_protein_g if summary else 0,
        "carbs_g": summary.total_carbs_g if summary else 0,
        "fat_g": summary.total_fat_g if summary else 0,
    }

    progress_pct = {}
    for key in ["calories", "protein_g", "carbs_g", "fat_g"]:
        goal_val = goals[key]
        consumed_val = consumed[key]
        if goal_val and goal_val > 0:
            progress_pct[key] = round((consumed_val / goal_val) * 100, 1)
        else:
            progress_pct[key] = None

    meal_responses = []
    for meal in meals:
        items = db.query(MealItem).filter(MealItem.meal_id == meal.id).all()
        meal_responses.append({
            "id": meal.id,
            "name": meal.name,
            "meal_date": meal.meal_date,
            "meal_type": meal.meal_type,
            "total_calories": meal.total_calories,
            "total_protein_g": meal.total_protein_g,
            "total_carbs_g": meal.total_carbs_g,
            "total_fat_g": meal.total_fat_g,
            "created_at": meal.created_at,
            "items": [{
                "id": item.id,
                "food_item_id": item.food_item_id,
                "food_name": db.query(FoodItem).filter(FoodItem.id == item.food_item_id).first().name if db.query(FoodItem).filter(FoodItem.id == item.food_item_id).first() else None,
                "quantity_g": item.quantity_g,
                "calories": item.calories,
                "protein_g": item.protein_g,
                "carbs_g": item.carbs_g,
                "fat_g": item.fat_g,
            } for item in items]
        })

    return {
        "date": today,
        "consumed": consumed,
        "goals": goals,
        "progress_pct": progress_pct,
        "meals_count": summary.meals_count if summary else 0,
        "goal_met": summary.goal_met if summary else False,
        "meals": meal_responses,
    }

def get_history(db: Session, user_id: str, from_date: date, to_date: date) -> list[dict]:
    summaries = db.query(DailySummary).filter(
        DailySummary.user_id == user_id,
        DailySummary.summary_date >= from_date,
        DailySummary.summary_date <= to_date
    ).order_by(DailySummary.summary_date.desc()).all()

    return [{
        "date": s.summary_date,
        "total_calories": s.total_calories,
        "meals_count": s.meals_count,
        "goal_met": s.goal_met,
    } for s in summaries]

def delete_meal(db: Session, user_id: str, meal_id: str):
    meal = db.query(Meal).filter(
        Meal.id == meal_id,
        Meal.user_id == user_id
    ).first()

    if not meal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comida no encontrada"
        )

    meal_date = meal.meal_date
    db.delete(meal)
    db.commit()

    _update_daily_summary(db, user_id, meal_date)
