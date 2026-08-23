from typing import List, Optional
from urllib.parse import unquote
from fastapi import APIRouter, HTTPException, Request, Depends
from models.math_models import SolveRequest, SolveResponse, RuleInfo
from models.auth_models import UserResponse
from services.rule_engine import RuleEngine
from services.auth_service import get_current_user

from database.db import save_query_history

router = APIRouter(
    prefix="/api/v1",
    tags=["Resolución Matemática General"]
)

engine = RuleEngine()


@router.get(
    "/pregunta",
    response_model=SolveResponse,
    summary="Consulta Libre Global (GET)",
    description="Resuelve cualquier planteamiento en lenguaje natural o matemático directo en el navegador (requiere estar autenticado)."
)
async def ask_question_get(
    request: Request,
    q: str = None,
    current_user: UserResponse = Depends(get_current_user)
):
    raw_query = request.url.query
    if raw_query:
        # Filtrar el token si viene en la query string
        parts = [p for p in raw_query.split("&") if not p.startswith("token=")]
        clean_raw = "&".join(parts)
        if clean_raw.startswith("q="):
            query_text = unquote(clean_raw[2:]).strip()
        else:
            query_text = unquote(clean_raw).strip()
    elif q:
        query_text = q
    else:
        query_text = "f(x) = 2*x, x=2"

    result = engine.ask(query_text)
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

    # Registrar en historial
    try:
        save_query_history(
            user_id=current_user.id,
            expression=result.input_expression,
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


@router.get(
    "/ask",
    response_model=SolveResponse,
    summary="Alias de Consulta Libre (GET)",
    include_in_schema=False
)
async def ask_alias_get(
    request: Request,
    q: str = None,
    current_user: UserResponse = Depends(get_current_user)
):
    return await ask_question_get(request, q, current_user)


@router.post(
    "/solve",
    response_model=SolveResponse,
    summary="Punto de Entrada Universal (POST)",
    description="Resuelve problemas de Cálculo o Álgebra aplicando reglas automáticas o personalizadas con desglose de pasos y LaTeX."
)
async def solve_problem_post(
    payload: SolveRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    result = engine.solve(payload)
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

    # Registrar en historial
    try:
        save_query_history(
            user_id=current_user.id,
            expression=result.input_expression,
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


@router.get(
    "/solve",
    response_model=SolveResponse,
    summary="Punto de Entrada Universal desde URL (GET)",
    description="Resuelve cualquier problema escribiendo los parámetros en la URL (requiere token)."
)
async def solve_problem_get(
    expr: str = "3*x^2 + 5*x - 4",
    category: str = "auto",
    operation: str = "auto",
    var: str = "x",
    order: int = 1,
    limit_point: str = None,
    a: str = None,
    b: str = None,
    steps: bool = True,
    current_user: UserResponse = Depends(get_current_user)
):
    request = SolveRequest(
        expression=expr,
        category=category,
        operation=operation,
        variable=var,
        order=order,
        limit_point=limit_point,
        lower_bound=a,
        upper_bound=b,
        show_steps=steps
    )
    result = engine.solve(request)
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

    # Registrar en historial
    try:
        save_query_history(
            user_id=current_user.id,
            expression=result.input_expression,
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


@router.get(
    "/rules",
    response_model=List[RuleInfo],
    summary="Listar Reglas y Operaciones Soportadas",
    description="Devuelve el catálogo completo de reglas de cálculo y álgebra configuradas en el motor."
)
async def list_rules():
    return engine.get_available_rules()
