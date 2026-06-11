from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_access_token
from fastapi import Header, HTTPException, status
from app.modules.users.schemas import UserProfile, UserGoalsUpdate
from app.modules.users import service

router = APIRouter(prefix="/user", tags=["Usuarios"])

def get_current_user_id(authorization: str = Header(...)) -> str:
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido"
        )
    token = authorization.replace("Bearer ", "")
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expirado o inválido"
        )
    return payload.get("sub")

@router.get("/profile", response_model=UserProfile)
def get_profile(user_id: str = Depends(get_current_user_id), db: Session = Depends(get_db)):
    return service.get_user_profile(db, user_id)

@router.put("/profile", response_model=UserProfile)
def update_profile(
    updates: UserGoalsUpdate,
    user_id: str = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return service.update_user_profile(db, user_id, updates)
