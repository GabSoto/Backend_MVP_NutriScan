-- ============================================================
-- NutriSnap API - Schema para Supabase (PostgreSQL)
-- Ejecutar en: Supabase Dashboard > SQL Editor
-- ============================================================

-- Tabla: users
CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    birth_date DATE,
    gender VARCHAR(50),
    height_cm FLOAT,
    weight_kg FLOAT,
    goal_calories FLOAT,
    goal_protein_g FLOAT,
    goal_carbs_g FLOAT,
    goal_fat_g FLOAT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Tabla: food_items
CREATE TABLE IF NOT EXISTS food_items (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    brand VARCHAR(255),
    source VARCHAR(50) DEFAULT 'custom',
    source_id VARCHAR(255),
    cal_per_100g FLOAT NOT NULL,
    prot_per_100g FLOAT NOT NULL,
    carbs_per_100g FLOAT NOT NULL,
    fat_per_100g FLOAT NOT NULL,
    fiber_per_100g FLOAT DEFAULT 0.0,
    sodium_per_100g FLOAT DEFAULT 0.0,
    is_custom BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla: meals
CREATE TABLE IF NOT EXISTS meals (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255),
    meal_date DATE NOT NULL,
    meal_type VARCHAR(50) NOT NULL,
    total_calories FLOAT DEFAULT 0.0,
    total_protein_g FLOAT DEFAULT 0.0,
    total_carbs_g FLOAT DEFAULT 0.0,
    total_fat_g FLOAT DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_meals_user_id ON meals(user_id);
CREATE INDEX IF NOT EXISTS idx_meals_meal_date ON meals(meal_date);

-- Tabla: meal_items
CREATE TABLE IF NOT EXISTS meal_items (
    id VARCHAR(36) PRIMARY KEY,
    meal_id VARCHAR(36) NOT NULL REFERENCES meals(id) ON DELETE CASCADE,
    food_item_id VARCHAR(36) NOT NULL REFERENCES food_items(id),
    quantity_g FLOAT NOT NULL,
    calories FLOAT NOT NULL,
    protein_g FLOAT NOT NULL,
    carbs_g FLOAT NOT NULL,
    fat_g FLOAT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_meal_items_meal_id ON meal_items(meal_id);

-- Tabla: food_analyses
CREATE TABLE IF NOT EXISTS food_analyses (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    meal_item_id VARCHAR(36),
    image_url VARCHAR(1000),
    ai_model VARCHAR(100) DEFAULT 'gemini-1.5-flash',
    detected_foods VARCHAR(2000),
    confidence FLOAT,
    processing_ms INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_food_analyses_user_id ON food_analyses(user_id);

-- Tabla: daily_summaries
CREATE TABLE IF NOT EXISTS daily_summaries (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    summary_date DATE NOT NULL,
    total_calories FLOAT DEFAULT 0.0,
    total_protein_g FLOAT DEFAULT 0.0,
    total_carbs_g FLOAT DEFAULT 0.0,
    total_fat_g FLOAT DEFAULT 0.0,
    meals_count INTEGER DEFAULT 0,
    goal_met BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    CONSTRAINT uq_user_daily_summary UNIQUE (user_id, summary_date)
);

CREATE INDEX IF NOT EXISTS idx_daily_summaries_user_id ON daily_summaries(user_id);
CREATE INDEX IF NOT EXISTS idx_daily_summaries_summary_date ON daily_summaries(summary_date);
