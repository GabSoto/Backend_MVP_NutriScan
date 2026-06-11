import json
import time
import base64
from io import BytesIO
from typing import Optional
import httpx
from PIL import Image
from app.core.config import settings
from app.modules.food.schemas import GeminiResponse

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/  :generateContent"

def compress_image(base64_string: str, max_size_mb: int = 5, quality: int = 80) -> str:
    if "," in base64_string:
        header, data = base64_string.split(",", 1)
    else:
        header, data = "", base64_string

    image_bytes = base64.b64decode(data)
    img = Image.open(BytesIO(image_bytes))

    output = BytesIO()
    img.save(output, format="JPEG", quality=quality)
    compressed = output.getvalue()

    if len(compressed) > max_size_mb * 1024 * 1024:
        raise ValueError(f"La imagen supera el tamaño máximo de {max_size_mb}MB")

    return base64.b64encode(compressed).decode("utf-8")

def build_prompt() -> str:
    return """Analiza esta imagen de comida y responde SOLO con un objeto JSON válido (sin markdown, sin ```).

{
  "dish_name": "Nombre del plato en español",
  "ingredients": ["ingrediente1", "ingrediente2", ...],
  "portion_estimated_g": 250,
  "confidence_score": 0.95
}

Reglas:
- dish_name: nombre descriptivo del plato
- ingredients: lista de ingredientes individuales detectados
- portion_estimated_g: peso total estimado de la porción en gramos
- confidence_score: 0.0 a 1.0, qué tan seguro estás de lo que ves
- Si no hay comida en la imagen, confidence_score debe ser < 0.3
- Responde ÚNICAMENTE el JSON, sin texto adicional"""

def analyze_image(base64_image: str) -> Optional[GeminiResponse]:
    compressed = compress_image(base64_image, max_size_mb=settings.MAX_IMAGE_SIZE_MB)

    payload = {
        "contents": [{
            "parts": [
                {"text": build_prompt()},
                {
                    "inline_data": {
                        "mime_type": "image/jpeg",
                        "data": compressed
                    }
                }
            ]
        }],
        "generation_config": {
            "temperature": 0.2,
            "max_output_tokens": 1024
        }
    }

    start = time.time()
    response = httpx.post(
        f"{GEMINI_API_URL}?key={settings.GEMINI_API_KEY}",
        json=payload,
        timeout=30
    )
    elapsed_ms = int((time.time() - start) * 1000)

    if response.status_code != 200:
        return None, elapsed_ms

    try:
        result = response.json()
        text = result["candidates"][0]["content"]["parts"][0]["text"]
        text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        data = json.loads(text)

        gemini_response = GeminiResponse(
            dish_name=data.get("dish_name", "Plato desconocido"),
            ingredients=data.get("ingredients", []),
            portion_estimated_g=float(data.get("portion_estimated_g", 200)),
            confidence_score=float(data.get("confidence_score", 0.0))
        )

        return gemini_response, elapsed_ms
    except (KeyError, IndexError, json.JSONDecodeError, ValueError):
        return None, elapsed_ms
