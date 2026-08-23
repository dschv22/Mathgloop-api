from fastapi import APIRouter, HTTPException, Depends
from models.math_models import (
    EquationRequest,
    SimplifyRequest,
    FactorRequest,
    SolveResponse,
)
from models.auth_models import UserResponse
from services.algebra.equation_solver import EquationSolver
from services.algebra.factor_solver import FactorSolver
from services.algebra.simplify_solver import SimplifySolver
from services.auth_service import get_current_user
from database.db import save_query_history

router = APIRouter(
    prefix="/api/v1/algebra",
    tags=["Álgebra"],
    dependencies=[Depends(get_current_user)]
)

equation_solver = EquationSolver()
factor_solver = FactorSolver()
simplify_solver = SimplifySolver()


def _save_history(user_id: int, result: SolveResponse):
    try:
        save_query_history(
            user_id=user_id,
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


@router.post(
    "/equation",
    response_model=SolveResponse,
    summary="Resolver Ecuación (POST)",
    description="Resuelve ecuaciones lineales y cuadráticas con discriminante y fórmula general."
)
async def solve_equation_post(
    payload: EquationRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    result = equation_solver.solve(
        expression_str=payload.expression,
        variable_str=payload.variable,
        show_steps=payload.show_steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    _save_history(current_user.id, result)
    return result


@router.get(
    "/equation",
    response_model=SolveResponse,
    summary="Resolver Ecuación desde URL (GET)",
    description="Resuelve ecuaciones escribiendo los parámetros en la URL (ej: /api/v1/algebra/equation?expr=x^2-5*x+6=0)"
)
async def solve_equation_get(
    expr: str = "x^2 - 5*x + 6 = 0",
    var: str = "x",
    steps: bool = True,
    current_user: UserResponse = Depends(get_current_user)
):
    result = equation_solver.solve(
        expression_str=expr,
        variable_str=var,
        show_steps=steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    _save_history(current_user.id, result)
    return result


@router.post(
    "/simplify",
    response_model=SolveResponse,
    summary="Simplificar Expresión (POST)",
    description="Simplifica expresiones algebraicas reduciendo términos semejantes."
)
async def solve_simplify_post(
    payload: SimplifyRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    result = simplify_solver.solve(
        expression_str=payload.expression,
        operation_type="simplify",
        show_steps=payload.show_steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    _save_history(current_user.id, result)
    return result


@router.get(
    "/simplify",
    response_model=SolveResponse,
    summary="Simplificar Expresión desde URL (GET)",
    description="Simplifica expresiones algebraicas directamente desde la URL."
)
async def solve_simplify_get(
    expr: str = "(x + 1)^2 - (x - 1)^2",
    steps: bool = True,
    current_user: UserResponse = Depends(get_current_user)
):
    result = simplify_solver.solve(
        expression_str=expr,
        operation_type="simplify",
        show_steps=steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    _save_history(current_user.id, result)
    return result


@router.post(
    "/expand",
    response_model=SolveResponse,
    summary="Expandir Expresión (POST)",
    description="Expande productos notables, potencias y polinomios."
)
async def solve_expand_post(
    payload: SimplifyRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    result = simplify_solver.solve(
        expression_str=payload.expression,
        operation_type="expand",
        show_steps=payload.show_steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    _save_history(current_user.id, result)
    return result


@router.get(
    "/expand",
    response_model=SolveResponse,
    summary="Expandir Expresión desde URL (GET)",
    description="Expande productos y binomios directamente desde la URL."
)
async def solve_expand_get(
    expr: str = "(x + 3)^3",
    steps: bool = True,
    current_user: UserResponse = Depends(get_current_user)
):
    result = simplify_solver.solve(
        expression_str=expr,
        operation_type="expand",
        show_steps=steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    _save_history(current_user.id, result)
    return result


@router.post(
    "/factor",
    response_model=SolveResponse,
    summary="Factorizar Expresión (POST)",
    description="Factoriza expresiones por factor común, diferencia de cuadrados o trinomios."
)
async def solve_factor_post(
    payload: FactorRequest,
    current_user: UserResponse = Depends(get_current_user)
):
    result = factor_solver.solve(
        expression_str=payload.expression,
        show_steps=payload.show_steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    _save_history(current_user.id, result)
    return result


@router.get(
    "/factor",
    response_model=SolveResponse,
    summary="Factorizar Expresión desde URL (GET)",
    description="Factoriza expresiones directamente desde la URL del navegador."
)
async def solve_factor_get(
    expr: str = "x^2 - 9",
    var: str = "x",
    steps: bool = True,
    current_user: UserResponse = Depends(get_current_user)
):
    result = factor_solver.solve(
        expression_str=expr,
        variable_str=var,
        show_steps=steps
    )
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error)
    _save_history(current_user.id, result)
    return result
