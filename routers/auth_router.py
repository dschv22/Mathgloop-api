from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from models.auth_models import (
    UserRegisterRequest,
    UserLoginRequest,
    TokenResponse,
    UserResponse,
)
from services.auth_service import (
    register_user,
    authenticate_user,
    get_current_user,
)

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Autenticación y Usuarios"]
)


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar Nuevo Usuario",
    description="Crea una nueva cuenta de usuario y devuelve el token JWT para comenzar a usar la API inmediatamente."
)
async def register(payload: UserRegisterRequest, response: Response):
    result = register_user(
        username=payload.username,
        email=payload.email,
        password=payload.password
    )
    token = result["token"]
    
    # Guardar Cookie en el navegador / WebView para acceso directo a URLs
    response.set_cookie(
        key="mathgloop_token",
        value=token,
        max_age=604800,  # 7 días
        path="/",
        samesite="lax",
        httponly=False
    )

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        username=result["user"]["username"],
        message=f"¡Bienvenido a MathGloop API, {result['user']['username']}! Tu cuenta ha sido creada exitosamente."
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Iniciar Sesión (JSON)",
    description="Inicia sesión con tu usuario/correo y contraseña para obtener un nuevo token JWT."
)
async def login_json(payload: UserLoginRequest, response: Response):
    result = authenticate_user(
        identifier=payload.username,
        password=payload.password
    )
    token = result["token"]

    # Guardar Cookie en el navegador / WebView para acceso directo a URLs
    response.set_cookie(
        key="mathgloop_token",
        value=token,
        max_age=604800,
        path="/",
        samesite="lax",
        httponly=False
    )

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        username=result["user"]["username"],
        message=f"Sesión iniciada correctamente como {result['user']['username']}."
    )


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="Iniciar Sesión (OAuth2 Form / Swagger UI)",
    description="Endpoint compatible con el botón 'Authorize' de Swagger UI."
)
async def login_oauth2(form_data: OAuth2PasswordRequestForm = Depends()):
    result = authenticate_user(
        identifier=form_data.username,
        password=form_data.password
    )
    return TokenResponse(
        access_token=result["token"],
        token_type="bearer",
        username=result["user"]["username"],
        message="Autenticación OAuth2 exitosa."
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Ver Perfil del Usuario Actual",
    description="Devuelve la información de la cuenta del usuario autenticado."
)
async def get_my_profile(current_user: UserResponse = Depends(get_current_user)):
    return current_user
