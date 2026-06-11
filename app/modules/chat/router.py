from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.users.router import get_current_user_id
from app.modules.chat.schemas import ChatRequest, ChatResponse
from app.modules.chat import service

router = APIRouter(prefix="/chat", tags=["Chat Nutricional"])

@router.post("", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    result = service.get_chat_response(db, user_id, request.message)
    return ChatResponse(**result)
