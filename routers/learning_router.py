from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, Query, HTTPException, status
from pydantic import BaseModel, Field
from models.auth_models import UserResponse
from services.auth_service import get_current_user
from database.db import (
    get_learning_stats,
    get_all_learned_patterns,
    save_or_update_learned_pattern,
)

router = APIRouter(
    prefix="/api/v1/learning",
    tags=["Motor de Auto-Aprendizaje e Inteligencia Artificial"]
)


class TeachPatternRequest(BaseModel):
    pattern_signature: str = Field(..., description="Firma o nombre del patrón a enseñar", example="derivada_cociente_trigonometrico")
    category: str = Field(..., description="Categoría (calculus o algebra)", example="calculus")
    operation: str = Field(..., description="Operación (derivative, integral, equation, etc.)", example="derivative")
    transformation_rule: Optional[str] = Field(None, description="Descripción de la regla matemática", example="d/dx [tan(x)] = sec^2(x)")
    notebook_template: Optional[str] = Field(None, description="Plantilla de transcripción para libreta", example="Aplicar identidad de tangente y regla del cociente")


@router.get(
    "/stats",
    summary="Estadísticas de Auto-Aprendizaje de la API",
    description="Muestra el total de patrones matemáticos aprendidos por la API, número de activaciones autónomas y nivel de confianza global."
)
async def learning_statistics(current_user: UserResponse = Depends(get_current_user)):
    return get_learning_stats()


@router.get(
    "/patterns",
    summary="Catálogo de Patrones Auto-Aprendidos",
    description="Devuelve la lista de todos los patrones, estructuras y atajos que el sistema ha adquirido y reforzado a través del uso continuo."
)
async def list_learned_patterns(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: UserResponse = Depends(get_current_user)
):
    patterns = get_all_learned_patterns(limit=limit, offset=offset)
    return {
        "total_returned": len(patterns),
        "patterns": patterns
    }


@router.post(
    "/teach",
    summary="Enseñar Nuevo Patrón o Regla Matemática",
    description="Permite registrar o reforzar una nueva regla o patrón matemático personalizado en la memoria persistente del motor."
)
async def teach_pattern(
    payload: TeachPatternRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    res = save_or_update_learned_pattern(
        pattern_signature=payload.pattern_signature,
        category=payload.category,
        operation=payload.operation,
        transformation_rule=payload.transformation_rule,
        notebook_template=payload.notebook_template,
        learned_from=f"taught_by: {current_user.username}"
    )
    return {
        "success": True,
        "message": f"Patrón '{payload.pattern_signature}' aprendido y memorizado exitosamente.",
        "details": res
    }
