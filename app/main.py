from app.core.config import settings
from app.core.database import engine, Base
from app.modules.auth.router import router as auth_router
from app.modules.users.router import router as users_router
from app.modules.food.router import router as food_router
from app.modules.meals.router import router as meals_router
from app.modules.chat.router import router as chat_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer

tags_metadata = [
    {
        "name": "Health",
        "description": "Verificacion de estado de la API",
    },
    {
        "name": "Auth",
        "description": "Registro y autenticacion de usuarios. El token JWT obtenido en `/auth/login` se usa como `Bearer` en los endpoints protegidos.",
    },
    {
        "name": "Users",
        "description": "Gestion de perfil de usuario y objetivos nutricionales personalizados.",
    },
    {
        "name": "Food",
        "description": "Analisis de fotos de alimentos con IA (Gemini) y busqueda en base de datos nutricional (FatSecret).",
    },
    {
        "name": "Meals",
        "description": "Registro de comidas diarias, resumen nutricional del dia e historial.",
    },
    {
        "name": "Chat",
        "description": "Asistente nutricional conversacional potenciado por IA con contexto diario del usuario.",
    },
]

security_scheme = HTTPBearer(
    scheme_name="Bearer JWT",
    description="Token JWT obtenido en `/auth/login`. Usar formato: `Bearer <token>`",
)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=(
        "API de NutriSnap: calculadora nutricional que analiza fotos de comida "
        "usando inteligencia artificial (Google Gemini) y.enriquece datos con FatSecret."
    ),
    version=settings.PROJECT_VERSION,
    openapi_tags=tags_metadata,
    contact={
        "name": "NutriSnap Team",
    },
    license_info={
        "name": "MIT",
    },
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(food_router)
app.include_router(meals_router)
app.include_router(chat_router)

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

@app.get("/health", tags=["Health"], summary="Verificar estado de la API")
def health_check():
    return {"status": "ok", "version": settings.PROJECT_VERSION}
