import os
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from models.auth_models import UserResponse
from models.math_models import SolveResponse
from services.auth_service import get_current_user
from services.ai_chatgpt_service import ChatGPTService
from database.db import save_query_history

router = APIRouter(
    prefix="/api/v1/ai",
    tags=["Inteligencia Artificial y ChatGPT"]
)


class AISolveRequest(BaseModel):
    prompt: str = Field(
        ...,
        description="Enunciado, problema verbal o consulta matemática en lenguaje natural.",
        example="Un proyectil es lanzado con velocidad inicial v(t) = 50 - 9.8*t. Encuentra la altura máxima alcanzada y el tiempo en que ocurre."
    )


class ChatMessage(BaseModel):
    role: str = Field(..., description="Rol del emisor: 'user' o 'assistant'", example="user")
    content: str = Field(..., description="Contenido del mensaje", example="¿Por qué la derivada de e^x es la misma función e^x?")


class AIChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(
        ...,
        description="Historial de mensajes de la conversación con el tutor.",
        example=[
            {"role": "user", "content": "¿Me puedes explicar paso a paso qué es la regla de la cadena con un ejemplo simple?"}
        ]
    )


@router.get(
    "/status",
    summary="Estado de Conexión de ChatGPT",
    description="Verifica si el modelo de ChatGPT (OpenAI GPT-4o / GPT-4o-mini) está configurado y listo para resolver problemas."
)
async def ai_status(current_user: UserResponse = Depends(get_current_user)):
    is_ready = ChatGPTService.is_available()
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    return {
        "chatgpt_enabled": is_ready,
        "active_model": model if is_ready else "Sin configurar (añade OPENAI_API_KEY en .env)",
        "provider": "OpenAI ChatGPT",
        "features": [
            "Comprensión de problemas verbales y aplicados",
            "Resolución de geometría y física matemática",
            "Tutor interactivo de dudas paso a paso",
            "Generación de formato de libreta estructurado"
        ]
    }


@router.post(
    "/solve",
    response_model=SolveResponse,
    summary="Resolver Problema Verbal o Avanzado con ChatGPT",
    description="Envía cualquier problema matemático, enunciado verbal o caso de estudio a ChatGPT para obtener la solución explicada paso a paso."
)
async def ai_solve(
    payload: AISolveRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    if not ChatGPTService.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El servicio de ChatGPT no está configurado en el servidor. Añade la variable OPENAI_API_KEY en tu archivo .env o en el panel de hosting."
        )

    result = ChatGPTService.solve_with_chatgpt(payload.prompt)
    if not result or not result.success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se pudo procesar la solicitud con ChatGPT. Verifica tu clave de OpenAI o saldo disponible."
        )

    # Guardar en historial del usuario
    try:
        save_query_history(
            user_id=current_user.id,
            expression=payload.prompt[:200],
            category=result.category,
            operation=result.operation,
            result=str(result.result),
            result_latex=result.result_latex,
            pattern_detected=result.pattern_detected,
            execution_time_ms=result.execution_time_ms
        )
    except Exception:
        pass

    return result


@router.post(
    "/chat",
    summary="Chat Interactivo con el Tutor Matemático",
    description="Permite al estudiante dialogar en tiempo real con el tutor de IA para aclarar conceptos, pedir más ejemplos o entender fórmulas."
)
async def ai_chat_tutor(
    payload: AIChatRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    if not ChatGPTService.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El servicio de ChatGPT no está configurado. Añade OPENAI_API_KEY en tu archivo .env."
        )

    msgs = [{"role": m.role, "content": m.content} for m in payload.messages]
    reply = ChatGPTService.chat_tutor(msgs)

    return {
        "reply": reply,
        "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    }
