import uuid
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.food_item import FoodItem
from app.models.food_analysis import FoodAnalysis
from app.modules.food.schemas import AnalyzeRequest, FoodResult, NutritionDetail
from app.modules.food.gemini import analyze_image
from app.modules.food import fatsecret
from typing import Optional

def search_food_items(db: Session, query: str, limit: int = 5) -> list[dict]:
    local_results = db.query(FoodItem).filter(
        FoodItem.name.ilike(f"%{query}%")
    ).limit(limit).all()

    results = []
    for item in local_results:
        results.append({
            "food_item_id": item.id,
            "name": item.name,
            "brand": item.brand,
            "source": item.source,
            "calories_per_100g": item.cal_per_100g,
            "protein_per_100g": item.prot_per_100g,
            "carbs_per_100g": item.carbs_per_100g,
            "fat_per_100g": item.fat_per_100g,
        })

    if len(results) < limit:
        print(f"\n--- [DEBUG] Buscando en FatSecret para la query: '{query}' ---")
        
        try:
            fatsecret_results = fatsecret.search_food_sync(query, limit=limit - len(results))
            print(f"--- [DEBUG] Resultados crudos de FatSecret: {fatsecret_results} ---")
        except Exception as e:
            print(f"--- [DEBUG] ERROR al llamar a search_food_sync: {e} ---")
            fatsecret_results = []

        for fs_item in fatsecret_results:
            fs_id = fs_item.get("food_id", fs_item.get("food_name", ""))
            fs_name = fs_item.get("food_name", "")
            print(f"--- [DEBUG] Procesando ítem de FatSecret: {fs_name} (ID: {fs_id}) ---")

            exists = db.query(FoodItem).filter(
                FoodItem.source_id == str(fs_id),
                FoodItem.source == "fatsecret"
            ).first()

            if not exists:
                food_detail = fatsecret.get_food_detail_sync(str(fs_id))
                nutrition = None
                if food_detail:
                    nutrition = fatsecret.parse_nutrition_per_100g(food_detail)

                # Control de Calidad: Si no tiene calorías reales, lo saltamos de inmediato
                if not nutrition or nutrition.calories <= 0:
                    print(f"--- [DEBUG] Saltando '{fs_name}' porque no tiene información nutricional real (0.0 kcal) ---")
                    continue

                # Instanciamos el objeto con los datos reales validados
                food_item = FoodItem(
                    name=fs_name,
                    brand=fs_item.get("brand_name"),
                    source="fatsecret",
                    source_id=str(fs_id),
                    cal_per_100g=nutrition.calories,
                    prot_per_100g=nutrition.protein_g,
                    carbs_per_100g=nutrition.carbs_g,
                    fat_per_100g=nutrition.fat_g,
                    fiber_per_100g=nutrition.fiber_g if nutrition.fiber_g else 0.0,
                    sodium_per_100g=nutrition.sodium_mg if nutrition.sodium_mg else 0.0,
                    is_custom=False
                )
                
                db.add(food_item)
                db.commit()
                db.refresh(food_item)
                print(f"--- [DEBUG] ¡Guardado con éxito en DB local con ID: {food_item.id}! ---")
                exists = food_item

            # Agregamos a los resultados solo si existe y tiene calorías válidas
            if exists and len(results) < limit:
                results.append({
                    "food_item_id": exists.id,
                    "name": exists.name,
                    "brand": exists.brand,
                    "source": exists.source,
                    "calories_per_100g": exists.cal_per_100g,
                    "protein_per_100g": exists.prot_per_100g,
                    "carbs_per_100g": exists.carbs_per_100g,
                    "fat_per_100g": exists.fat_per_100g,
                })

    return results

def find_or_create_food_item(db: Session, ingredient_name: str, portion_g: float) -> tuple[Optional[FoodItem], float]:
    item = db.query(FoodItem).filter(
        FoodItem.name.ilike(f"%{ingredient_name}%"),
        FoodItem.source == "custom"
    ).first()

    if item:
        return item, portion_g

    fs_results = fatsecret.search_food_sync(ingredient_name, limit=1)

    if fs_results:
        fs_id = fs_results[0].get("food_id", "")
        food_detail = fatsecret.get_food_detail_sync(str(fs_id))
        nutrition = None
        if food_detail:
            nutrition = fatsecret.parse_nutrition_per_100g(food_detail)

        item = FoodItem(
            name=ingredient_name,
            source="fatsecret",
            source_id=str(fs_id),
            cal_per_100g=nutrition.calories if nutrition else 130,
            prot_per_100g=nutrition.protein_g if nutrition else 2.7,
            carbs_per_100g=nutrition.carbs_g if nutrition else 28.2,
            fat_per_100g=nutrition.fat_g if nutrition else 0.3,
            fiber_per_100g=nutrition.fiber_g if nutrition else 0,
            sodium_per_100g=nutrition.sodium_mg if nutrition else 0,
            is_custom=False
        )
        db.add(item)
        db.commit()
        db.refresh(item)
        return item, portion_g

    item = FoodItem(
        name=ingredient_name,
        source="custom",
        cal_per_100g=130,
        prot_per_100g=2.7,
        carbs_per_100g=28.2,
        fat_per_100g=0.3,
        is_custom=True
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item, portion_g

def analyze_food_image(db: Session, user_id: str, request: AnalyzeRequest) -> FoodResult:
    gemini_result, processing_ms = analyze_image(request.image_base64)

    if gemini_result is None or gemini_result.confidence_score < 0.5:
        if gemini_result:
            analysis = FoodAnalysis(
                user_id=user_id,
                image_url=None,
                ai_model="gemini-2.5-flash",
                detected_foods=str(gemini_result.ingredients),
                confidence=gemini_result.confidence_score,
                processing_ms=processing_ms
            )
            db.add(analysis)
            db.commit()
            db.refresh(analysis)

            return FoodResult(
                analysis_id=analysis.id,
                dish_name=gemini_result.dish_name,
                confidence_score=gemini_result.confidence_score,
                low_confidence=True,
                detected_ingredients=gemini_result.ingredients,
                portion_estimated_g=gemini_result.portion_estimated_g,
                nutrition=NutritionDetail(calories=0, protein_g=0, carbs_g=0, fat_g=0),
                processing_ms=processing_ms
            )
        else:
            analysis = FoodAnalysis(
                user_id=user_id,
                image_url=None,
                ai_model="gemini-2.5-flash",
                detected_foods="",
                confidence=0.0,
                processing_ms=processing_ms
            )
            db.add(analysis)
            db.commit()
            db.refresh(analysis)

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No se detectó ningún alimento en la imagen"
            )

    total_nutrition = NutritionDetail(
        calories=0.0, protein_g=0.0, carbs_g=0.0, fat_g=0.0, fiber_g=0.0, sodium_mg=0.0
    )
    detected_foods = []

    for ingredient in gemini_result.ingredients:
        portion_share = gemini_result.portion_estimated_g / max(len(gemini_result.ingredients), 1)
        food_item, _ = find_or_create_food_item(db, ingredient, portion_share)

        if food_item:
            factor = portion_share / 100.0
            total_nutrition.calories += food_item.cal_per_100g * factor
            total_nutrition.protein_g += food_item.prot_per_100g * factor
            total_nutrition.carbs_g += food_item.carbs_per_100g * factor
            total_nutrition.fat_g += food_item.fat_per_100g * factor
            total_nutrition.fiber_g += (food_item.fiber_per_100g or 0) * factor
            total_nutrition.sodium_mg += (food_item.sodium_per_100g or 0) * factor

        detected_foods.append(ingredient)

    analysis = FoodAnalysis(
        user_id=user_id,
        image_url=None,
        ai_model="gemini-2.5-flash",
        detected_foods=str(detected_foods),
        confidence=gemini_result.confidence_score,
        processing_ms=processing_ms
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    return FoodResult(
        analysis_id=analysis.id,
        dish_name=gemini_result.dish_name,
        confidence_score=gemini_result.confidence_score,
        low_confidence=False,
        detected_ingredients=detected_foods,
        portion_estimated_g=gemini_result.portion_estimated_g,
        nutrition=total_nutrition,
        processing_ms=processing_ms
    )
