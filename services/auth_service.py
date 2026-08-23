import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import bcrypt
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer

from database.db import (
    create_user,
    get_user_by_username_or_email,
    get_user_by_id,
)
from models.auth_models import UserResponse

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "mathgloop_super_secret_jwt_key_2026_xYz987")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 días de sesión

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
    auto_error=False
)


def hash_password(password: str) -> str:
    """Genera el hash seguro de la contraseña usando bcrypt."""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica si la contraseña en texto plano coincide con el hash almacenado."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Genera un nuevo JWT token de acceso."""
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def register_user(username: str, email: str, password: str) -> Dict[str, Any]:
    """Valida y registra un nuevo usuario en la base de datos."""
    # Verificar si el usuario o email ya existen
    existing = get_user_by_username_or_email(username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El nombre de usuario '{username}' ya está registrado."
        )

    existing_email = get_user_by_username_or_email(email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El correo electrónico '{email}' ya está registrado."
        )

    hashed = hash_password(password)
    user_record = create_user(username, email, hashed)
    token = create_access_token({"sub": str(user_record["id"]), "username": user_record["username"]})
    return {
        "user": user_record,
        "token": token
    }


def authenticate_user(identifier: str, password: str) -> Dict[str, Any]:
    """Verifica credenciales y devuelve el usuario si son correctas."""
    user = get_user_by_username_or_email(identifier)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas: usuario o correo no encontrado.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not verify_password(password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas: contraseña incorrecta.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token({"sub": str(user["id"]), "username": user["username"]})
    return {
        "user": {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "created_at": user["created_at"],
            "is_active": bool(user["is_active"])
        },
        "token": token
    }


async def get_current_user(
    request: Request,
    header_token: Optional[str] = Depends(oauth2_scheme)
) -> UserResponse:
    """
    Dependencia de seguridad que valida el JWT token desde:
    1. Header HTTP 'Authorization: Bearer <token>'
    2. Cookies del navegador 'mathgloop_token' (sesión automática tras login web)
    3. Query parameter de URL '?token=<token>'
    """
    token = header_token

    # 1. Si no viene en header OAuth2, verificar en Header Authorization manual
    if not token and "authorization" in request.headers:
        auth_h = request.headers.get("authorization")
        if auth_h and auth_h.lower().startswith("bearer "):
            token = auth_h[7:].strip()

    # 2. Verificar en Cookies del navegador / WebView (sesión iniciada en el portal)
    if not token and "mathgloop_token" in request.cookies:
        token = request.cookies.get("mathgloop_token")

    # 3. Verificar en parámetros de URL (?token=...)
    if not token and "token" in request.query_params:
        token = request.query_params.get("token")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Acceso no autorizado: Debes iniciar sesión o registrarte para usar MathGloop API. Si estás en el navegador, inicia sesión en http://127.0.0.1:8000/ o envía tu token en el Header 'Authorization: Bearer <token>' o '?token=<token>'.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token inválido: falta información de usuario."
            )
        user_id = int(user_id_str)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado. Por favor inicia sesión nuevamente en http://127.0.0.1:8000/"
        )

    user = get_user_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El usuario asociado a este token ya no existe."
        )

    return UserResponse(
        id=user["id"],
        username=user["username"],
        email=user["email"],
        created_at=user["created_at"],
        is_active=bool(user["is_active"])
    )
