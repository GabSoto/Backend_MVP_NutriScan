import httpx
import time
from typing import Optional
from app.core.config import settings
from app.modules.food.schemas import NutritionDetail

FATSECRET_AUTH_URL = "https://oauth.fatsecret.com/connect/token"
FATSECRET_API_URL = "https://platform.fatsecret.com/rest/server.api"

_access_token: Optional[str] = None
_token_expires_at: float = 0

def get_access_token() -> str:
    global _access_token, _token_expires_at

    if _access_token and time.time() < _token_expires_at - 60:
        return _access_token

    response = httpx.post(
        FATSECRET_AUTH_URL,
        data={"grant_type": "client_credentials", "scope": "basic"},
        auth=(settings.FATSECRET_CLIENT_ID, settings.FATSECRET_CLIENT_SECRET),
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )

    if response.status_code != 200:
        raise Exception("Error al autenticar con FatSecret")

    data = response.json()
    _access_token = data["access_token"]
    _token_expires_at = time.time() + data["expires_in"]
    return _access_token

def search_food_sync(query: str, limit: int = 5) -> list[dict]:
    token = get_access_token()
    params = {
        "method": "foods.search",
        "format": "json",
        "search_expression": query,
        "max_results": limit
    }
    headers = {"Authorization": f"Bearer {token}"}

    response = httpx.get(FATSECRET_API_URL, params=params, headers=headers)
    if response.status_code != 200:
        return []

    data = response.json()
    foods = data.get("foods", {}).get("food", [])
    if isinstance(foods, dict):
        foods = [foods]
    return foods

def get_food_detail_sync(food_id: str) -> Optional[dict]:
    token = get_access_token()
    params = {
        "method": "food.get.v4",
        "format": "json",
        "food_id": food_id
    }
    headers = {"Authorization": f"Bearer {token}"}

    response = httpx.get(FATSECRET_API_URL, params=params, headers=headers)
    if response.status_code != 200:
        return None

    return response.json()

def parse_nutrition_from_fatsecret(food_data: dict) -> Optional[NutritionDetail]:
    try:
        servings = food_data.get("food", {}).get("servings", {}).get("serving", [])
        if isinstance(servings, dict):
            servings = [servings]

        if not servings:
            return None

        serving = servings[0]
        return NutritionDetail(
            calories=float(serving.get("calories", 0)),
            protein_g=float(serving.get("protein", 0)),
            carbs_g=float(serving.get("carbohydrate", 0)),
            fat_g=float(serving.get("fat", 0)),
            fiber_g=float(serving.get("fiber", 0)),
            sodium_mg=float(serving.get("sodium", 0))
        )
    except (KeyError, ValueError, TypeError):
        return None

def parse_nutrition_per_100g(food_data: dict) -> Optional[NutritionDetail]:
    try:
        servings = food_data.get("food", {}).get("servings", {}).get("serving", [])
        if isinstance(servings, dict):
            servings = [servings]

        if not servings:
            return None

        serving = servings[0]
        metric_serving = serving.get("metric_serving_amount", None)
        serving_desc = serving.get("serving_description", "")

        multiplier = 1.0
        if metric_serving:
            metric_serving = float(metric_serving)
            if metric_serving > 0:
                multiplier = 100.0 / metric_serving
        elif "100g" in serving_desc or "100 ml" in serving_desc:
            multiplier = 1.0

        return NutritionDetail(
            calories=float(serving.get("calories", 0)) * multiplier,
            protein_g=float(serving.get("protein", 0)) * multiplier,
            carbs_g=float(serving.get("carbohydrate", 0)) * multiplier,
            fat_g=float(serving.get("fat", 0)) * multiplier,
            fiber_g=float(serving.get("fiber", 0)) * multiplier,
            sodium_mg=float(serving.get("sodium", 0)) * multiplier
        )
    except (KeyError, ValueError, TypeError):
        return None
