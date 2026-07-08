import time
import base64
from io import BytesIO
from typing import Optional, Tuple
from PIL import Image
from google import genai
from google.genai import types
from app.core.config import settings
from app.modules.food.schemas import GeminiResponse

def get_pil_image(base64_string: str, max_size_mb: int = 5, quality: int = 80) -> Image.Image:
    """
    Limpia el base64, lo descomprime y retorna un objeto nativo de PIL.Image
    optimizado y comprimido para el SDK.
    """
    if "," in base64_string:
        _, data = base64_string.split(",", 1)
    else:
        data = base64_string

    image_bytes = base64.b64decode(data)
    img = Image.open(BytesIO(image_bytes))

    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    # Comprimimos la imagen bajando la calidad en memoria
    output = BytesIO()
    img.save(output, format="JPEG", quality=quality)
    output.seek(0)
    
    # Retornamos el objeto Image limpio listo para el SDK
    return Image.open(output)

def build_prompt() -> str:
    return """Analiza detalladamente esta imagen de comida. Identifica el nombre del plato en español, 
    los ingredientes individuales que lo componen y estima el peso total de la porción en gramos.
    Si no logras detectar ningún alimento o la imagen no corresponde a comida, asegúrate de asignar 
    un valor de confidence_score menor a 0.3."""

def analyze_image(base64_image: str) -> Tuple[Optional[GeminiResponse], int]:
    start = time.time()
    try:
        img_objeto = get_pil_image(base64_image, max_size_mb=settings.MAX_IMAGE_SIZE_MB)
    except Exception as e:
        print(f"Error procesando o comprimiendo la imagen: {e}")
        return None, 0

    try:
        client = genai.Client(api_key=settings.GEMINI_API_KEY)

        config = types.GenerateContentConfig(
            temperature=0.2,
            max_output_tokens=1024,
            response_mime_type="application/json",
            response_schema=GeminiResponse, # Tu clase Pydantic de NutriScan
        )

        response = client.models.generate_content(
            model='gemini-3.5-flash',
            contents=[img_objeto, build_prompt()],
            config=config
        )
        elapsed_ms = int((time.time() - start) * 1000)

        # 👑 SOLUCIÓN: El SDK ya parseó el JSON en un objeto del tipo GeminiResponse
        gemini_response: Optional[GeminiResponse] = response.parsed

        if not gemini_response:
            # Plan de respaldo por si falló la asignación nativa
            return None, elapsed_ms

        return gemini_response, elapsed_ms

    except Exception as e:
        elapsed_ms = int((time.time() - start) * 1000)
        print(f"Error en la integración oficial de Gemini: {e}")
        return None, elapsed_ms