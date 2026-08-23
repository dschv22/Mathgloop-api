import re
import time
from typing import Dict, List, Any
from models.math_models import (
    SolveRequest,
    SolveResponse,
    CategoryEnum,
    OperationEnum,
    RuleInfo,
)
from services.calculus.derivative_solver import DerivativeSolver
from services.calculus.integral_solver import IntegralSolver
from services.calculus.limit_solver import LimitSolver
from services.algebra.equation_solver import EquationSolver
from services.algebra.factor_solver import FactorSolver
from services.algebra.simplify_solver import SimplifySolver
from services.eval_solver import EvalSolver
from services.base_solver import BaseSolver
from services.repair_engine import ExpressionAutoCompleter
from services.learning_engine import SelfLearningEngine
from services.ai_chatgpt_service import ChatGPTService
from database.db import save_or_update_learned_pattern


class RuleEngine:
    """
    Motor Central de Reglas Inteligentes, Auto-Aprendizaje y ChatGPT AI.
    Aplica auto-reparación sintáctica, despacho por reglas estándar,
    comprensión profunda con ChatGPT y auto-aprendizaje continuo.
    """

    def __init__(self):
        self.derivative_solver = DerivativeSolver()
        self.integral_solver = IntegralSolver()
        self.limit_solver = LimitSolver()
        self.equation_solver = EquationSolver()
        self.factor_solver = FactorSolver()
        self.simplify_solver = SimplifySolver()
        self.eval_solver = EvalSolver()

    def ask(self, query_str: str) -> SolveResponse:
        """
        Punto de entrada para consultas libres en texto plano o navegador.
        Ej: 'f(x) = 2x, x=2', 'derivar sen(2x)', 'x^2 - 5x + 6 = 0', o problemas verbales.
        """
        raw_query = str(query_str).strip()

        # 0. Si es un problema verbal complejo y ChatGPT está activo, resolver directamente con IA
        word_problem_triggers = ["un auto", "un objeto", "halla el", "halla la", "calcula el", "calcula la", "encuentra el", "encuentra la", "determina el", "determina la", "si un", "si una", "área bajo", "maximizar", "minimizar"]
        query_lower = raw_query.lower()
        if any(trig in query_lower for trig in word_problem_triggers) and ChatGPTService.is_available():
            ai_res = ChatGPTService.solve_with_chatgpt(raw_query)
            if ai_res and ai_res.success:
                self._record_learning(ai_res)
                return ai_res

        # 1. Auto-reparación y normalización autónoma
        repaired_query, repairs = ExpressionAutoCompleter.auto_repair(raw_query)

        # 2. Extraer puntos de evaluación y variables
        cleaned_text, detected_var, detected_point = BaseSolver.clean_math_text(repaired_query)
        var = detected_var or "x"

        # Si incluye punto de evaluación (ej: "f(x) = 2x, x=2")
        if detected_point is not None:
            res = self.eval_solver.solve(
                expression_str=repaired_query,
                variable_str=var,
                evaluation_point=detected_point,
                show_steps=True
            )
            if res.success:
                self._record_learning(res)
                return res

        # Si es una ecuación
        if "=" in cleaned_text and not cleaned_text.startswith("f(") and not cleaned_text.startswith("y="):
            res = self.equation_solver.solve(
                expression_str=cleaned_text,
                variable_str=var,
                show_steps=True
            )
            if res.success:
                self._record_learning(res)
                return res

        # Detección por palabras clave
        query_lower = raw_query.lower()
        if any(w in query_lower for w in ["derivar", "derivada", "diff", "d/dx"]):
            expr_to_diff = re.sub(r'^(?:derivar|derivada|diff|d/dx)\s*', '', cleaned_text, flags=re.IGNORECASE).strip()
            res = self.derivative_solver.solve(
                expression_str=expr_to_diff or cleaned_text,
                variable_str=var,
                show_steps=True
            )
            if res.success:
                self._record_learning(res)
                return res

        if any(w in query_lower for w in ["integrar", "integral", "antiderivada", "∫"]):
            expr_to_int = re.sub(r'^(?:integrar|integral|antiderivada|∫)\s*', '', cleaned_text, flags=re.IGNORECASE).strip()
            res = self.integral_solver.solve(
                expression_str=expr_to_int or cleaned_text,
                variable_str=var,
                show_steps=True
            )
            if res.success:
                self._record_learning(res)
                return res

        if any(w in query_lower for w in ["limite", "límite", "lim"]):
            expr_to_lim = re.sub(r'^(?:limite|límite|lim)\s*', '', cleaned_text, flags=re.IGNORECASE).strip()
            res = self.limit_solver.solve(
                expression_str=expr_to_lim or cleaned_text,
                variable_str=var,
                show_steps=True
            )
            if res.success:
                self._record_learning(res)
                return res

        # Resolver por defecto a través de SolveRequest
        req = SolveRequest(
            expression=repaired_query,
            category=CategoryEnum.AUTO,
            operation=OperationEnum.AUTO,
            variable=var,
            show_steps=True
        )
        return self.solve(req)

    def solve(self, request: SolveRequest) -> SolveResponse:
        """
        Punto de entrada principal para resolver cualquier problema estructurado.
        Si alguna regla especializada falla, activa el motor de autoaprendizaje autónomo.
        """
        # 1. Auto-reparar la expresión antes de procesar
        repaired_expr, repairs = ExpressionAutoCompleter.auto_repair(request.expression)
        
        cleaned_text, detected_var, detected_point = BaseSolver.clean_math_text(repaired_expr)
        var = request.variable if request.variable != "x" else (detected_var or "x")

        # Evaluación en punto
        if detected_point is not None and request.operation in [OperationEnum.AUTO, "evaluation"]:
            res = self.eval_solver.solve(
                expression_str=repaired_expr,
                variable_str=var,
                evaluation_point=detected_point,
                show_steps=request.show_steps
            )
            if res.success:
                self._record_learning(res)
                return res

        category, operation = self._determine_category_and_operation(request, cleaned_text)

        try:
            # Reglas de Cálculo
            if category == CategoryEnum.CALCULUS:
                if operation == OperationEnum.DERIVATIVE:
                    res = self.derivative_solver.solve(
                        expression_str=cleaned_text,
                        variable_str=var,
                        order=request.order or 1,
                        evaluation_point=detected_point,
                        show_steps=request.show_steps
                    )
                elif operation == OperationEnum.INTEGRAL:
                    res = self.integral_solver.solve(
                        expression_str=cleaned_text,
                        variable_str=var,
                        lower_bound=request.lower_bound,
                        upper_bound=request.upper_bound,
                        show_steps=request.show_steps
                    )
                elif operation == OperationEnum.LIMIT:
                    point = request.limit_point if request.limit_point is not None else (detected_point or "0")
                    direction = request.limit_direction or "+-"
                    res = self.limit_solver.solve(
                        expression_str=cleaned_text,
                        variable_str=var,
                        point_str=point,
                        direction=direction,
                        show_steps=request.show_steps
                    )
                else:
                    res = self.derivative_solver.solve(cleaned_text, var, show_steps=request.show_steps)

            # Reglas de Álgebra
            elif category == CategoryEnum.ALGEBRA:
                if operation == OperationEnum.EQUATION:
                    res = self.equation_solver.solve(
                        expression_str=cleaned_text if "=" in cleaned_text else f"{cleaned_text} = 0",
                        variable_str=var,
                        show_steps=request.show_steps
                    )
                elif operation == OperationEnum.FACTOR:
                    res = self.factor_solver.solve(
                        expression_str=cleaned_text,
                        variable_str=var,
                        show_steps=request.show_steps
                    )
                elif operation in [OperationEnum.SIMPLIFY, OperationEnum.EXPAND]:
                    op_type = "expand" if operation == OperationEnum.EXPAND else "simplify"
                    res = self.simplify_solver.solve(
                        expression_str=cleaned_text,
                        variable_str=var,
                        operation_type=op_type,
                        show_steps=request.show_steps
                    )
                else:
                    res = self.simplify_solver.solve(cleaned_text, var, show_steps=request.show_steps)
            else:
                res = self.simplify_solver.solve(cleaned_text, var, show_steps=request.show_steps)

            if res.success:
                self._record_learning(res)
                return res

        except Exception:
            pass

        # -------------------------------------------------------------
        # Fallback de Auto-Aprendizaje Autónomo (Self-Learning Fallback)
        # -------------------------------------------------------------
        fallback_res = SelfLearningEngine.resolve_with_learning(
            expression_str=repaired_expr,
            category=str(category),
            operation=str(operation),
            variable_str=var,
            show_steps=request.show_steps
        )
        if fallback_res.success:
            self._record_learning(fallback_res)
            return fallback_res

        # Si el motor local no pudo y ChatGPT está configurado, usar ChatGPT AI
        if ChatGPTService.is_available():
            ai_res = ChatGPTService.solve_with_chatgpt(request.expression)
            if ai_res and ai_res.success:
                self._record_learning(ai_res)
                return ai_res

        return fallback_res

    def _determine_category_and_operation(self, request: SolveRequest, cleaned_text: str):
        """Determina la categoría y operación matemática de forma adaptativa."""
        cat = request.category
        op = request.operation

        if cat != CategoryEnum.AUTO and op != OperationEnum.AUTO:
            return cat, op

        # Si contiene '=' es ecuación
        if "=" in cleaned_text and not cleaned_text.startswith("f(") and not cleaned_text.startswith("y="):
            return CategoryEnum.ALGEBRA, OperationEnum.EQUATION

        # Si contiene funciones trascendentes trigonométricas o exponenciales
        if any(f in cleaned_text.lower() for f in ["sin", "cos", "tan", "exp", "log", "sqrt"]):
            return CategoryEnum.CALCULUS, OperationEnum.DERIVATIVE

        # Si el usuario especificó cálculo
        if cat == CategoryEnum.CALCULUS:
            return CategoryEnum.CALCULUS, (op if op != OperationEnum.AUTO else OperationEnum.DERIVATIVE)

        # Si el usuario especificó álgebra
        if cat == CategoryEnum.ALGEBRA:
            return CategoryEnum.ALGEBRA, (op if op != OperationEnum.AUTO else OperationEnum.SIMPLIFY)

        # Por defecto Álgebra Simplificación
        return CategoryEnum.ALGEBRA, OperationEnum.SIMPLIFY

    def _record_learning(self, response: SolveResponse):
        """Refuerza el aprendizaje en la base de datos de patrones."""
        try:
            sig = f"{response.category}_{response.operation}_{response.input_expression[:25].replace(' ', '_')}"
            save_or_update_learned_pattern(
                pattern_signature=sig,
                category=response.category,
                operation=response.operation,
                transformation_rule=response.rule_applied,
                notebook_template=response.pattern_detected,
                learned_from=f"success_calc: {response.input_expression}"
            )
        except Exception:
            pass

    def get_available_rules(self) -> List[RuleInfo]:
        """Alias para obtener catálogo de reglas."""
        return self.get_rules_catalog()

    def get_rules_catalog(self) -> List[RuleInfo]:
        """Devuelve el catálogo de reglas disponibles en el motor."""
        return [
            RuleInfo(
                rule_id="derivative_power",
                name="Regla de la Potencia (Derivación)",
                category=CategoryEnum.CALCULUS,
                operation=OperationEnum.DERIVATIVE,
                description="d/dx [x^n] = n * x^(n-1)",
                latex_formula="\\frac{d}{dx}[x^n] = n x^{n-1}"
            ),
            RuleInfo(
                rule_id="derivative_chain",
                name="Regla de la Cadena (Derivación)",
                category=CategoryEnum.CALCULUS,
                operation=OperationEnum.DERIVATIVE,
                description="d/dx [f(g(x))] = f'(g(x)) * g'(x)",
                latex_formula="\\frac{d}{dx}[f(g(x))] = f'(g(x)) \\cdot g'(x)"
            ),
            RuleInfo(
                rule_id="integral_power",
                name="Regla de la Potencia (Integración)",
                category=CategoryEnum.CALCULUS,
                operation=OperationEnum.INTEGRAL,
                description="∫ x^n dx = (x^(n+1))/(n+1) + C (para n ≠ -1)",
                latex_formula="\\int x^n dx = \\frac{x^{n+1}}{n+1} + C"
            ),
            RuleInfo(
                rule_id="algebra_quadratic_formula",
                name="Fórmula General de la Ecuación Cuadrática",
                category=CategoryEnum.ALGEBRA,
                operation=OperationEnum.EQUATION,
                description="x = (-b ± √(b^2 - 4ac)) / (2a)",
                latex_formula="x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}"
            ),
            RuleInfo(
                rule_id="algebra_difference_of_squares",
                name="Diferencia de Cuadrados",
                category=CategoryEnum.ALGEBRA,
                operation=OperationEnum.FACTOR,
                description="a^2 - b^2 = (a - b)(a + b)",
                latex_formula="a^2 - b^2 = (a - b)(a + b)"
            ),
            RuleInfo(
                rule_id="autonomous_learning",
                name="Motor Autónomo de Auto-Aprendizaje y Auto-Completado",
                category=CategoryEnum.AUTO,
                operation=OperationEnum.AUTO,
                description="Aprende patrones estructurales, auto-repara expresiones y sintetiza soluciones automáticamente.",
                latex_formula="\\mathcal{M}_{\\text{learned}} \\leftarrow \\text{Pattern}(f(x))"
            )
        ]
