from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from urllib.parse import urlparse, urlencode, urlunparse
from app.core.config import settings

VALID_PG_PARAMS = {"sslmode", "connect_timeout", "application_name"}

def sanitize_database_url(url: str) -> str:
    if not url.startswith("postgresql"):
        return url
    parsed = urlparse(url)
    if not parsed.query:
        return url
    params = dict(p.split("=", 1) for p in parsed.query.split("&") if "=" in p)
    filtered = {k: v for k, v in params.items() if k in VALID_PG_PARAMS}
    new_query = urlencode(filtered) if filtered else ""
    return urlunparse(parsed._replace(query=new_query))

db_url = sanitize_database_url(settings.DATABASE_URL)

connect_args = {}
if db_url.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    db_url,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
