from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.auth.schemas import RegisterRequest, RegisterResponse, LoginRequest, TokenResponse
from app.modules.auth import service

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar nuevo usuario",
    description="Crea una cuenta nueva con email, password y nombre completo. El email debe ser unico.",
    responses={
        201: {"description": "Usuario registrado exitosamente"},
        400: {"description": "El email ya esta registrado"},
    },
)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    return service.register_user(db, request)

@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Iniciar sesion",
    description="Autentica al usuario con email y password. Retorna un token JWT valido para usar en endpoints protegidos.",
    responses={
        200: {"description": "Login exitoso"},
        401: {"description": "Credenciales invalidas"},
    },
)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    return service.authenticate_user(db, request)
