from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from models.auth_models import UserResponse
from models.history_models import (
    HistoryItemResponse,
    HistoryListResponse,
    UserStatsResponse,
    ClassificationRequest,
)
from services.classifier import ProblemClassifier, ClassificationResult
from services.auth_service import get_current_user
from database.db import (
    get_user_history,
    get_history_by_id,
    clear_user_history,
    get_user_stats,
)

router = APIRouter(
    prefix="/api/v1",
    tags=["Historial de Consultas y Estadísticas"]
)


@router.get(
    "/history",
    response_model=HistoryListResponse,
    summary="Ver Historial de Consultas del Usuario",
    description="Devuelve la lista paginada de todos los problemas de cálculo y álgebra resueltos por el usuario autenticado."
)
async def list_my_history(
    limit: int = Query(20, ge=1, le=100, description="Cantidad máxima de registros"),
    offset: int = Query(0, ge=0, description="Paginación offset"),
    category: Optional[str] = Query(None, description="Filtrar por categoría: 'calculus', 'algebra' o 'all'"),
    current_user: UserResponse = Depends(get_current_user)
):
    rows = get_user_history(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
        category=category
    )
    items = [HistoryItemResponse(**r) for r in rows]
    return HistoryListResponse(
        total_records=len(items),
        items=items
    )


@router.get(
    "/history/stats",
    response_model=UserStatsResponse,
    summary="Estadísticas de Uso del Usuario",
    description="Muestra el total de problemas resueltos, tiempo promedio de cómputo y distribución por cálculo y álgebra."
)
async def get_my_stats(current_user: UserResponse = Depends(get_current_user)):
    stats = get_user_stats(user_id=current_user.id)
    return UserStatsResponse(**stats)


@router.get(
    "/history/{history_id}",
    response_model=HistoryItemResponse,
    summary="Detalle de una Consulta del Historial",
    description="Obtiene los datos completos de una consulta previa específica realizada por el usuario."
)
async def get_single_history_item(
    history_id: int,
    current_user: UserResponse = Depends(get_current_user)
):
    item = get_history_by_id(history_id=history_id, user_id=current_user.id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No se encontró el registro de historial #{history_id} para este usuario."
        )
    return HistoryItemResponse(**item)


@router.delete(
    "/history",
    summary="Borrar Historial de Consultas",
    description="Elimina todas las consultas guardadas en el historial del usuario autenticado."
)
async def delete_my_history(current_user: UserResponse = Depends(get_current_user)):
    deleted = clear_user_history(user_id=current_user.id)
    return {
        "success": True,
        "message": f"Se eliminaron {deleted} registros de tu historial de consultas.",
        "deleted_count": deleted
    }


@router.post(
    "/classify",
    response_model=ClassificationResult,
    summary="Clasificación Automática de Problemas",
    description="Analiza cualquier expresión matemática o enunciado y determina si corresponde a Cálculo o Álgebra, la operación recomendada y el nivel de confianza."
)
async def classify_problem(
    payload: ClassificationRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    result = ProblemClassifier.classify(payload.query)
    return result


@router.get(
    "/classify",
    response_model=ClassificationResult,
    summary="Clasificación Automática desde URL (GET)",
    description="Permite clasificar una expresión directamente desde la barra de direcciones del navegador."
)
async def classify_problem_get(
    q: str = Query("3*x^2 + 5*x - 4", description="Expresión o enunciado a clasificar"),
    current_user: UserResponse = Depends(get_current_user)
):
    result = ProblemClassifier.classify(q)
    return result
