from fastapi import APIRouter, HTTPException, Depends
from models.math_models import (
    DerivativeRequest,
    IntegralRequest,
    LimitRequest,
    SolveResponse,
)
from services.calculus.derivative_solver import DerivativeSolver
from services.calculus.integral_solver import IntegralSolver
from services.calculus.limit_solver import LimitSolver
from services.auth_service import get_current_user

from database.db import save_query_history
from models.auth_models import UserResponse

router = APIRouter(
    prefix="/api/v1/calculus",
    tags=["Cálculo (Diferencial e Integral)"],
    dependencies=[Depends(get_current_user)]
)

derivative_solver = DerivativeSolver()
integral_solver = IntegralSolver()
limit_solver = LimitSolver()


@router.post(
    "/derivative",
    response_model=SolveResponse,
    summary="Resolver Derivada (POST)",
    description="Calcula la derivada aplicando reglas de derivación con desglose paso a paso y LaTeX."
)
async def solve_derivative_post(
    payload: DerivativeRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    result = derivative_solver.solve(
        expression_str=payload.expression,
        variable_str=payload.variable,
        order=payload.order,
        show_steps=payload.show_steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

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
    "/derivative",
    response_model=SolveResponse,
    summary="Resolver Derivada desde URL (GET)",
    description="Permite resolver derivadas directamente escribiendo los parámetros en la URL del navegador."
)
async def solve_derivative_get(
    expr: str = "3*x^2 + 5*x - 4",
    var: str = "x",
    order: int = 1,
    steps: bool = True,
    current_user: UserResponse = Depends(get_current_user)
):
    result = derivative_solver.solve(
        expression_str=expr,
        variable_str=var,
        order=order,
        show_steps=steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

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


@router.post(
    "/integral",
    response_model=SolveResponse,
    summary="Resolver Integral (POST)",
    description="Calcula antiderivadas o integrales definidas aplicando el Teorema Fundamental del Cálculo."
)
async def solve_integral_post(
    payload: IntegralRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    result = integral_solver.solve(
        expression_str=payload.expression,
        variable_str=payload.variable,
        lower_bound=payload.lower_bound,
        upper_bound=payload.upper_bound,
        show_steps=payload.show_steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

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
    "/integral",
    response_model=SolveResponse,
    summary="Resolver Integral desde URL (GET)",
    description="Permite resolver integrales directamente escribiendo los parámetros en la URL del navegador."
)
async def solve_integral_get(
    expr: str = "3*x^2 + 2*x",
    var: str = "x",
    a: str = None,
    b: str = None,
    steps: bool = True,
    current_user: UserResponse = Depends(get_current_user)
):
    result = integral_solver.solve(
        expression_str=expr,
        variable_str=var,
        lower_bound=a,
        upper_bound=b,
        show_steps=steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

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


@router.post(
    "/limit",
    response_model=SolveResponse,
    summary="Resolver Límite (POST)",
    description="Evalúa el límite de una función, detecta formas indeterminadas (0/0) y aplica factorización o regla de L'Hôpital."
)
async def solve_limit_post(
    payload: LimitRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    result = limit_solver.solve(
        expression_str=payload.expression,
        variable_str=payload.variable,
        point_str=payload.point,
        direction=payload.direction,
        show_steps=payload.show_steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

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
    "/limit",
    response_model=SolveResponse,
    summary="Resolver Límite desde URL (GET)",
    description="Permite resolver límites directamente desde la URL del navegador."
)
async def solve_limit_get(
    expr: str = "(x^2 - 4)/(x - 2)",
    var: str = "x",
    point: str = "2",
    direction: str = "+-",
    steps: bool = True,
    current_user: UserResponse = Depends(get_current_user)
):
    result = limit_solver.solve(
        expression_str=expr,
        variable_str=var,
        point_str=point,
        direction=direction,
        show_steps=steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)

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
