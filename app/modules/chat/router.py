from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.users.router import get_current_user_id
from app.modules.chat.schemas import ChatRequest, ChatResponse
from app.modules.chat import service

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post(
    "",
    response_model=ChatResponse,
    summary="Consultar asistente nutricional",
    description=(
        "Envia un mensaje al asistente nutricional con IA. "
        "El asistente tiene contexto del resumen diario del usuario "
        "(calorias consumidas, objetivos, comidas del dia) para dar respuestas personalizadas."
    ),
    responses={
        200: {"description": "Respuesta del asistente"},
        401: {"description": "Token invalido o expirado"},
    },
)
def chat(
    request: ChatRequest,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    result = service.get_chat_response(db, user_id, request.message)
    return ChatResponse(**result)
