from datetime import date
from sqlalchemy.orm import Session
from google import genai
from google.genai import types

from app.models.user import User
from app.models.daily_summary import DailySummary
from app.core.config import settings

def build_system_prompt(user: User, summary: DailySummary) -> str:
    goals = f"""
Metas del usuario:
- Calorías: {user.goal_calories or 'No configurado'} kcal
- Proteína: {user.goal_protein_g or 'No configurado'} g
- Carbohidratos: {user.goal_carbs_g or 'No configurado'} g
- Grasa: {user.goal_fat_g or 'No configurado'} g
""" if any([user.goal_calories, user.goal_protein_g, user.goal_carbs_g, user.goal_fat_g]) else "El usuario no tiene metas nutricionales configuradas todavía."

    consumed = f"""
Consumo del día de hoy ({date.today()}):
- Calorías: {summary.total_calories:.1f} kcal
- Proteína: {summary.total_protein_g:.1f} g
- Carbohidratos: {summary.total_carbs_g:.1f} g
- Grasa: {summary.total_fat_g:.1f} g
- Comidas registradas: {summary.meals_count}
- Meta cumplida: {'Sí' if summary.goal_met else 'No'}
""" if summary else f"El usuario aún no ha registrado comidas hoy ({date.today()})."

    return f"""Eres un asistente nutricional profesional, amigable y en español.

{goals}
{consumed}

IMPORTANTE: Esta herramienta es solo informativa y no reemplaza el consejo médico profesional. Siempre recomienda consultar con un profesional de la salud para decisiones dietéticas importantes.

Responde de manera concisa, útil y en español. Si te preguntan por datos que no tienes (como comidas de días anteriores), indícalo amablemente."""


def get_chat_response(db: Session, user_id: str, message: str) -> dict:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {"reply": "Usuario no encontrado.", "context_used": None}

    today = date.today()
    summary = db.query(DailySummary).filter(
        DailySummary.user_id == user_id,
        DailySummary.summary_date == today
    ).first()

    system_prompt = build_system_prompt(user, summary)

    try:
        # 1. Inicializamos el cliente oficial (igual que hiciste en la imagen)
        client = genai.Client(api_key=settings.GEMINI_API_KEY)

        # 2. Configuramos los parámetros del modelo usando types.GenerateContentConfig
        # Nota: El SDK maneja el system_instruction de manera nativa en la config.
        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.7,
            max_output_tokens=1024,
        )

        # 3. Realizamos la llamada limpia usando 'gemini-2.5-flash'
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=message,
            config=config
        )

        # 4. Extraemos el texto de la respuesta directamente
        reply_text = response.text
        context_used = f"daily_summary_{today}" if summary else None

        # Mantenemos tu regla del Disclaimer automático si no cumplió metas
        if summary and not summary.goal_met:
            reply_text += "\n\n💡 *Recuerda: Esta información es solo orientativa. Consulta a un profesional de la salud para planes personalizados.*"

        return {
            "reply": reply_text,
            "context_used": context_used
        }

    except Exception as e:
        print(f"Error en la integración oficial de Gemini Chat: {e}")
        return {
            "reply": "Lo siento, no pude procesar tu consulta en este momento. Por favor intenta más tarde.",
            "context_used": None
        }