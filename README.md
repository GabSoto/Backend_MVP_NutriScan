# 🥗 NutriSnap — Backend API

Backend del MVP de **NutriSnap**, una calculadora nutricional que analiza fotos de comida usando inteligencia artificial.

Construido con **FastAPI**, **SQLite**, **Gemini Flash** (análisis de imágenes) y **FatSecret API** (base de datos nutricional).

---

## Tabla de Contenidos

- [Stack Tecnológico](#stack-tecnológico)
- [Módulos](#módulos)
- [Endpoints](#endpoints)
- [Modelo ER](#modelo-er)
- [Reglas de Negocio](#reglas-de-negocio)
- [Flujo de Datos](#flujo-de-datos)
- [Instalación y ejecución](#instalación-y-ejecución)

---

## Stack Tecnológico

| Capa | Tecnología | Rol |
|---|---|---|
| Framework | FastAPI 0.111+ | API REST async |
| Base de datos | SQLite + SQLAlchemy | Persistencia local |
| Migraciones | Alembic | Control de esquema |
| IA Vision | Gemini 1.5 Flash | Reconocimiento de alimentos en foto |
| Nutrición | FatSecret REST API | Valores nutricionales por alimento |
| Autenticación | JWT (PyJWT) | Sesiones de usuario |
| Validación | Pydantic v2 | Schemas de entrada/salida |
| Servidor | Uvicorn | ASGI dev/prod |

---

## Módulos

```
app/
├── main.py                  # Entrada FastAPI, registro de routers
├── core/
│   ├── config.py            # Variables de entorno (.env)
│   ├── security.py          # Hashing de contraseñas, generación JWT
│   └── database.py          # Engine SQLite, SessionLocal, Base
├── modules/
│   ├── auth/
│   │   ├── router.py        # POST /auth/register, POST /auth/login
│   │   ├── service.py       # Lógica de registro y autenticación
│   │   └── schemas.py       # RegisterRequest, LoginRequest, TokenResponse
│   ├── users/
│   │   ├── router.py        # GET/PUT /user/profile
│   │   ├── service.py       # CRUD de usuario y metas
│   │   └── schemas.py       # UserProfile, UserGoalsUpdate
│   ├── food/
│   │   ├── router.py        # POST /food/analyze, GET /food/search
│   │   ├── analyzer.py      # Orquestador: Gemini → FatSecret → cálculo
│   │   ├── gemini.py        # Cliente Gemini Flash (vision)
│   │   ├── fatsecret.py     # Cliente FatSecret REST API
│   │   └── schemas.py       # AnalyzeRequest, FoodResult, NutritionDetail
│   ├── meals/
│   │   ├── router.py        # POST/GET /meals, GET /meals/today, GET /meals/history
│   │   ├── service.py       # Guardar comidas, calcular daily_summary
│   │   └── schemas.py       # MealCreate, MealResponse, DailySummary
│   └── chat/
│       ├── router.py        # POST /chat
│       ├── service.py       # Contexto nutricional + llamada a Gemini
│       └── schemas.py       # ChatRequest, ChatResponse
└── models/
    ├── user.py              # ORM: tabla users
    ├── meal.py              # ORM: tablas meals y meal_items
    ├── food_item.py         # ORM: tabla food_items
    ├── food_analysis.py     # ORM: tabla food_analyses
    └── daily_summary.py     # ORM: tabla daily_summaries
```

---

## Endpoints

### Auth

| Método | Ruta | Descripción | Auth |
|---|---|---|---|
| `POST` | `/auth/register` | Registro de nuevo usuario | No |
| `POST` | `/auth/login` | Login, retorna JWT | No |

#### POST `/auth/register`
```json
// Request
{
  "email": "ana@email.com",
  "password": "S3gura!",
  "full_name": "Ana García"
}

// Response 201
{
  "id": "uuid",
  "email": "ana@email.com",
  "full_name": "Ana García",
  "created_at": "2025-01-10T12:00:00Z"
}
```

#### POST `/auth/login`
```json
// Request
{ "email": "ana@email.com", "password": "S3gura!" }

// Response 200
{ "access_token": "eyJ...", "token_type": "bearer", "expires_in": 86400 }
```

---

### Usuarios

| Método | Ruta | Descripción | Auth |
|---|---|---|---|
| `GET` | `/user/profile` | Obtiene perfil y metas del usuario | JWT |
| `PUT` | `/user/profile` | Actualiza metas nutricionales | JWT |

#### PUT `/user/profile`
```json
// Request (todos los campos opcionales)
{
  "full_name": "Ana García",
  "weight_kg": 63.5,
  "height_cm": 165,
  "birth_date": "1995-04-22",
  "gender": "female",
  "goal_calories": 1800,
  "goal_protein_g": 120,
  "goal_carbs_g": 200,
  "goal_fat_g": 60
}
```

---

### Análisis de Alimentos

| Método | Ruta | Descripción | Auth |
|---|---|---|---|
| `POST` | `/food/analyze` | Analiza una foto y retorna nutrición | JWT |
| `GET` | `/food/search` | Busca alimento por nombre en FatSecret | JWT |

#### POST `/food/analyze`

Este es el endpoint principal del MVP. Recibe la imagen como base64 o URL.

```json
// Request
{
  "image_base64": "data:image/jpeg;base64,/9j/...",
  "meal_type": "lunch"
}

// Response 200
{
  "analysis_id": "uuid",
  "dish_name": "Lomo saltado con arroz",
  "confidence_score": 0.87,
  "detected_ingredients": ["lomo de res", "papa amarilla", "arroz blanco", "tomate"],
  "portion_estimated_g": 350,
  "nutrition": {
    "calories": 612,
    "protein_g": 38.4,
    "carbs_g": 72.1,
    "fat_g": 18.9,
    "fiber_g": 3.2,
    "sodium_mg": 890
  },
  "processing_ms": 2340
}
```

#### GET `/food/search?q=arroz&limit=5`
```json
// Response 200
{
  "results": [
    {
      "food_item_id": "uuid",
      "name": "Arroz blanco cocido",
      "brand": null,
      "source": "fatsecret",
      "calories_per_100g": 130,
      "protein_per_100g": 2.7,
      "carbs_per_100g": 28.2,
      "fat_per_100g": 0.3
    }
  ]
}
```

---

### Comidas

| Método | Ruta | Descripción | Auth |
|---|---|---|---|
| `POST` | `/meals` | Guarda una comida en el historial | JWT |
| `GET` | `/meals/today` | Resumen nutricional del día actual | JWT |
| `GET` | `/meals/history` | Historial por rango de fechas | JWT |
| `DELETE` | `/meals/{meal_id}` | Elimina una comida del historial | JWT |

#### POST `/meals`
```json
// Request
{
  "name": "Almuerzo del martes",
  "meal_date": "2025-01-10",
  "meal_type": "lunch",
  "analysis_id": "uuid-del-analisis",
  "items": [
    {
      "food_item_id": "uuid",
      "quantity_g": 350
    }
  ]
}
```

#### GET `/meals/today`
```json
// Response 200
{
  "date": "2025-01-10",
  "consumed": {
    "calories": 1240,
    "protein_g": 78.5,
    "carbs_g": 145.0,
    "fat_g": 38.2
  },
  "goals": {
    "calories": 1800,
    "protein_g": 120,
    "carbs_g": 200,
    "fat_g": 60
  },
  "progress_pct": {
    "calories": 68.9,
    "protein_g": 65.4,
    "carbs_g": 72.5,
    "fat_g": 63.7
  },
  "meals_count": 2,
  "goal_met": false,
  "meals": [ ... ]
}
```

#### GET `/meals/history?from=2025-01-01&to=2025-01-10`
```json
// Response 200
{
  "days": [
    {
      "date": "2025-01-10",
      "total_calories": 1240,
      "meals_count": 2,
      "goal_met": false
    }
  ]
}
```

---

### Chat Nutricional

| Método | Ruta | Descripción | Auth |
|---|---|---|---|
| `POST` | `/chat` | Pregunta al asistente con contexto del día | JWT |

#### POST `/chat`
```json
// Request
{
  "message": "¿Cuántas proteínas me faltan para llegar a mi meta de hoy?"
}

// Response 200
{
  "reply": "Llevas 78.5g de proteína hoy y tu meta es 120g. Te faltan 41.5g — equivalente a unos 200g de pechuga de pollo o 6 claras de huevo.",
  "context_used": "daily_summary_2025-01-10"
}
```

---

## Modelo ER

```
┌─────────────────────────────┐
│           users             │
├─────────────────────────────┤
│ id             UUID  PK     │
│ email          TEXT  UNIQUE │
│ password_hash  TEXT         │
│ full_name      TEXT         │
│ birth_date     DATE         │
│ gender         TEXT         │
│ height_cm      REAL         │
│ weight_kg      REAL         │
│ goal_calories  REAL         │
│ goal_protein_g REAL         │
│ goal_carbs_g   REAL         │
│ goal_fat_g     REAL         │
│ created_at     DATETIME     │
│ updated_at     DATETIME     │
└──────────────┬──────────────┘
               │ 1
               │
       ┌───────┼────────┬──────────────────┐
       │ *     │ *      │ *                │ *
       ▼       ▼        ▼                  ▼
┌──────────┐ ┌────────────────┐  ┌──────────────────┐
│  meals   │ │ food_analyses  │  │ daily_summaries  │
├──────────┤ ├────────────────┤  ├──────────────────┤
│ id    PK │ │ id          PK │  │ id            PK │
│ user_id  │ │ user_id     FK │  │ user_id       FK │
│ name     │ │ meal_item_id   │  │ summary_date     │
│ meal_date│ │ image_url      │  │ total_calories   │
│ meal_type│ │ ai_model       │  │ total_protein_g  │
│ total_   │ │ detected_foods │  │ total_carbs_g    │
│ calories │ │ confidence     │  │ total_fat_g      │
│ ...macros│ │ processing_ms  │  │ meals_count      │
│ created_at│ │ created_at    │  │ goal_met BOOL    │
└────┬─────┘ └────────────────┘  └──────────────────┘
     │ 1
     │ *
┌────────────────────┐
│     meal_items     │
├────────────────────┤
│ id          UUID PK│
│ meal_id     FK     │
│ food_item_id FK    │
│ quantity_g  REAL   │
│ calories    REAL   │
│ protein_g   REAL   │
│ carbs_g     REAL   │
│ fat_g       REAL   │
└────────┬───────────┘
         │ *
         │ 1
┌────────────────────┐
│     food_items     │
├────────────────────┤
│ id           UUID PK│
│ name         TEXT  │
│ brand        TEXT  │
│ source       TEXT  │  ← 'fatsecret' | 'custom'
│ source_id    TEXT  │
│ cal_per_100g REAL  │
│ prot_per_100g REAL │
│ carbs_per_100g REAL│
│ fat_per_100g REAL  │
│ fiber_per_100g REAL│
│ sodium_per_100g REAL│
│ is_custom    BOOL  │
│ created_at   DATETIME│
└────────────────────┘

Cardinalidades:
  users        1 ──< *  meals
  users        1 ──< *  food_analyses
  users        1 ──< *  daily_summaries
  meals        1 ──< *  meal_items
  food_items   1 ──< *  meal_items
  meal_items   1 ──o 1  food_analyses   (opcional)
```

---

## Reglas de Negocio

### RN-01 — Registro de usuario
- El email debe ser único en el sistema.
- La contraseña se almacena como hash bcrypt. Nunca en texto plano.
- Los campos de metas nutricionales son opcionales en el registro; se configuran desde `/user/profile`.

### RN-02 — Autenticación
- El JWT tiene vigencia de **24 horas**.
- Todos los endpoints excepto `/auth/register` y `/auth/login` requieren el header `Authorization: Bearer <token>`.
- Un usuario solo puede acceder a sus propios recursos (verificado por `user_id` del token).

### RN-03 — Análisis de imagen
- La imagen debe enviarse en JPEG o PNG, tamaño máximo **5 MB**.
- El backend comprime la imagen a calidad 80% antes de enviarla a Gemini para reducir latencia y costo.
- Si Gemini retorna `confidence_score < 0.5`, la respuesta incluye un flag `low_confidence: true` y se recomienda al usuario confirmar el alimento manualmente.
- Cada análisis se persiste en `food_analyses` independientemente de si el usuario lo guarda como comida, para trazabilidad.

### RN-04 — Búsqueda y caché de alimentos
- Al identificar un alimento, el backend primero busca en la tabla `food_items` local (SQLite) antes de llamar a FatSecret.
- Si el alimento ya existe localmente (mismo `source_id`), se usa el registro cacheado y **no** se realiza la llamada a FatSecret.
- Los alimentos recuperados de FatSecret se persisten en `food_items` con `source = 'fatsecret'` para futuras consultas.

### RN-05 — Registro de comidas
- El `meal_type` acepta únicamente: `breakfast`, `lunch`, `dinner`, `snack`.
- Los macros de cada `meal_item` se calculan en el backend a partir de `quantity_g` y los valores per 100g del `food_item`. El cliente nunca envía los macros calculados.
- Al guardar o eliminar una comida, el backend recalcula y actualiza automáticamente el registro de `daily_summaries` correspondiente.

### RN-06 — Resumen diario
- Existe **un único** registro de `daily_summaries` por usuario por fecha (restricción UNIQUE en `(user_id, summary_date)`).
- `goal_met` se marca `true` únicamente si **todas** las metas configuradas (calorías, proteína, carbohidratos y grasa) tienen un progreso entre 90% y 110%.
- Si el usuario no tiene metas configuradas, `goal_met` siempre es `false`.

### RN-07 — Chat nutricional
- El servicio de chat incluye automáticamente en el prompt el `daily_summary` del día actual del usuario.
- El historial de mensajes del chat **no se persiste** en el MVP; cada llamada a `/chat` es independiente.
- Las respuestas del chat no reemplazan consejo médico profesional; el sistema incluye un disclaimer en el primer mensaje de cada sesión.

### RN-08 — Eliminación de datos
- Eliminar una comida (`DELETE /meals/{meal_id}`) elimina en cascada sus `meal_items` asociados.
- Los registros de `food_analyses` y `food_items` **no** se eliminan en cascada; son datos de referencia.

---

## Flujo de Datos

### Flujo 1 — Análisis de foto (endpoint principal)

```
App Android
    │
    │  POST /food/analyze
    │  { image_base64, meal_type }
    ▼
┌─────────────────────────────────────┐
│  food/router.py                     │
│  Valida JWT → Valida tamaño imagen  │
└──────────────────┬──────────────────┘
                   │
                   ▼
┌─────────────────────────────────────┐
│  food/analyzer.py                   │
│                                     │
│  1. Comprime imagen a JPEG 80%      │
│  2. Llama a gemini.py               │
└────────────┬──────────────┬─────────┘
             │              │
             ▼              ▼ (si falla)
┌────────────────┐   ┌──────────────────────┐
│  gemini.py     │   │  Retorna error 422    │
│                │   │  "No se detectó       │
│  Gemini Flash  │   │   ningún alimento"    │
│  vision API    │   └──────────────────────┘
│                │
│  Retorna:      │
│  - dish_name   │
│  - ingredients │
│  - portion_g   │
│  - confidence  │
└───────┬────────┘
        │
        ▼
┌─────────────────────────────────────┐
│  food/analyzer.py                   │
│                                     │
│  3. Para cada ingrediente:          │
│     a. Busca en food_items (SQLite) │
│     b. Si no existe → FatSecret API │
│     c. Persiste resultado en DB     │
│  4. Calcula macros totales          │
│     según portion_g estimada        │
│  5. Guarda food_analysis en DB      │
└──────────────────┬──────────────────┘
                   │
                   ▼
┌─────────────────────────────────────┐
│  Respuesta JSON al cliente          │
│  { analysis_id, dish_name,          │
│    nutrition, confidence_score }    │
└─────────────────────────────────────┘
```

### Flujo 2 — Guardar comida y actualizar resumen diario

```
App Android
    │
    │  POST /meals
    │  { analysis_id, items, meal_type }
    ▼
┌─────────────────────────────────────┐
│  meals/router.py                    │
│  Valida JWT → Valida body           │
└──────────────────┬──────────────────┘
                   │
                   ▼
┌─────────────────────────────────────┐
│  meals/service.py                   │
│                                     │
│  1. Crea registro en meals          │
│  2. Para cada item:                 │
│     - Calcula macros desde food_item│
│       usando quantity_g             │
│     - Inserta en meal_items         │
│  3. Suma macros → actualiza meal    │
│  4. Llama a _update_daily_summary() │
└──────────────────┬──────────────────┘
                   │
                   ▼
┌─────────────────────────────────────┐
│  _update_daily_summary()            │
│                                     │
│  SELECT SUM(macros)                 │
│  FROM meal_items → meals            │
│  WHERE user_id AND meal_date=today  │
│                                     │
│  UPSERT en daily_summaries          │
│  Evalúa goal_met (90%-110% metas)   │
└──────────────────┬──────────────────┘
                   │
                   ▼
            Respuesta 201
```

### Flujo 3 — Chat nutricional con contexto

```
App Android
    │
    │  POST /chat
    │  { message: "¿Cuánta proteína me falta?" }
    ▼
┌─────────────────────────────────────┐
│  chat/service.py                    │
│                                     │
│  1. Carga daily_summary del usuario │
│     para la fecha actual            │
│  2. Construye el prompt:            │
│     system: "Eres un asistente      │
│      nutricional. El usuario ha     │
│      consumido hoy: X kcal,         │
│      Yg proteína... Su meta es..."  │
│  3. user: mensaje del usuario       │
└──────────────────┬──────────────────┘
                   │
                   ▼
         Gemini Flash API
         (modo texto, sin visión)
                   │
                   ▼
            Respuesta al cliente
            { reply, context_used }
```

---

## Instalación y Ejecución

```bash
# Clonar el repositorio
git clone https://github.com/tu-usuario/nutrisnap-backend.git
cd nutrisnap-backend

# Crear entorno virtual
python -m venv venv
source venv/bin/activate       # Linux/macOS
venv\Scripts\activate          # Windows

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tus claves:
#   GEMINI_API_KEY=...
#   FATSECRET_CLIENT_ID=...
#   FATSECRET_CLIENT_SECRET=...
#   JWT_SECRET_KEY=...

# Ejecutar migraciones
alembic upgrade head

# Iniciar servidor de desarrollo
uvicorn app.main:app --reload --port 8000
```

La documentación interactiva estará disponible en:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## Variables de Entorno

| Variable | Descripción | Requerida |
|---|---|---|
| `GEMINI_API_KEY` | API key de Google AI Studio | Sí |
| `FATSECRET_CLIENT_ID` | Client ID de FatSecret | Sí |
| `FATSECRET_CLIENT_SECRET` | Client Secret de FatSecret | Sí |
| `JWT_SECRET_KEY` | Clave secreta para firmar JWT | Sí |
| `JWT_EXPIRE_HOURS` | Vigencia del token (default: 24) | No |
| `MAX_IMAGE_SIZE_MB` | Tamaño máximo de imagen (default: 5) | No |
| `DATABASE_URL` | Path SQLite (default: `./nutrisnap.db`) | No |

---

*MVP v0.1 — NutriSnap Backend*