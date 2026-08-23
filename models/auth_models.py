from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Nombre de usuario único", example="estudiante1")
    email: EmailStr = Field(..., description="Correo electrónico", example="estudiante@mathgloop.com")
    password: str = Field(..., min_length=6, description="Contraseña (mínimo 6 caracteres)", example="secreto123")


class UserLoginRequest(BaseModel):
    username: str = Field(..., description="Nombre de usuario o correo electrónico", example="estudiante1")
    password: str = Field(..., description="Contraseña", example="secreto123")


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT Bearer token de autenticación")
    token_type: str = Field(default="bearer", description="Tipo de token")
    username: str = Field(..., description="Nombre de usuario autenticado")
    message: Optional[str] = Field(default=None, description="Mensaje de bienvenida")


class UserResponse(BaseModel):
    id: int = Field(..., description="ID del usuario")
    username: str = Field(..., description="Nombre de usuario")
    email: str = Field(..., description="Correo electrónico")
    created_at: str = Field(..., description="Fecha de registro")
    is_active: bool = Field(default=True, description="Estado de la cuenta")
