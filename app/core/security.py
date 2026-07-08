from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext
from app.core.config import settings  # Asegúrate de que apunte a tu config

# Configuración limpia de passlib
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- HASHING DE CONTRASEÑAS ---
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# --- MANEJO DE TOKENS JWT ---
def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRE_HOURS)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm="HS256")
    return encoded_jwt

def decode_access_token(token: str) -> dict:
    try:
        # PyJWT valida automáticamente la firma Y la expiración ('exp')
        decoded_token = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=["HS256"])
        return decoded_token
    except jwt.ExpiredSignatureError:
        # El token expiró formalmente
        return None
    except jwt.PyJWTError:
        # El token es inválido, fue manipulado o no se pudo decodificar
        return None