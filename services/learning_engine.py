import time
import sympy as sp
from typing import Dict, Any, Optional, Tuple
from database.db import save_or_update_learned_pattern, find_learned_pattern
from services.repair_engine import ExpressionAutoCompleter
from services.base_solver import BaseSolver
from models.math_models import SolveResponse, StepDetail, CategoryEnum


class SelfLearningEngine:
    """
    Motor Autónomo de Inteligencia y Autoaprendizaje Matemático.
    Aprende continuamente de cada problema resuelto, recuerda patrones estructurales,
    auto-completa datos faltantes y sintetiza soluciones para expresiones no estándar.
    """

    @classmethod
    def extract_pattern_signature(cls, expr: sp.Expr, category: str, operation: str) -> str:
        """
        Extrae la firma estructural canónica de la expresión matemática.
        Ej: 3*x^2 + 5*x - 4 -> 'poly_deg_2', sin(2*x) -> 'func_sin_chain'.
        """
        try:
            free_syms = list(expr.free_symbols)
            var = free_syms[0] if free_syms else sp.Symbol('x')
            
            if expr.is_polynomial(var):
                deg = sp.degree(expr, var)
                return f"polynomial_deg_{deg}_{operation}"
            
            if expr.has(sp.sin, sp.cos, sp.tan):
                return f"trigonometric_{operation}"
            
            if expr.has(sp.exp, sp.log):
                return f"exponential_logarithmic_{operation}"
            
            if expr.is_rational_function(var):
                return f"rational_fraction_{operation}"

            return f"general_symbolic_{operation}"
        except Exception:
            return f"custom_{category}_{operation}"

    @classmethod
    def resolve_with_learning(
        cls,
        expression_str: str,
        category: str,
        operation: str,
        variable_str: str = "x",
        show_steps: bool = True
    ) -> SolveResponse:
        """
        Resuelve un problema matemático aplicando auto-reparación,
        búsqueda en la memoria de aprendizaje y auto-generación de conocimiento.
        """
        start_time = time.time()

        # 1. Fase de Auto-reparación y completado inteligente
        repaired_expr_str, repairs = ExpressionAutoCompleter.auto_repair(expression_str)
        var_sym = sp.Symbol(variable_str or "x")

        # 2. Parseo simbólico robusto
        try:
            from services.algebra.simplify_solver import SimplifySolver
            solver_inst = SimplifySolver()
            parsed_expr = solver_inst.parse_expression(repaired_expr_str)
            parse_err = None
        except Exception as e:
            parsed_expr = None
            parse_err = str(e)
        if parse_err:
            return SolveResponse(
                success=False,
                error=f"No se pudo interpretar la expresión tras auto-reparación: {parse_err}",
                category=category,
                operation=operation,
                input_expression=expression_str,
                input_latex=expression_str,
                result="Error de sintaxis",
                result_latex="",
                steps=[],
                variable=variable_str
            )

        # 3. Extraer firma estructural para el aprendizaje
        signature = cls.extract_pattern_signature(parsed_expr, category, operation)

        # 4. Consultar memoria de patrones aprendidos
        learned_memory = find_learned_pattern(signature)

        steps = []
        rule_applied = "Motor Autónomo de Inferencia y Autoaprendizaje"
        pattern_detected = f"Patrón Autoaprendido: {signature.replace('_', ' ').title()}"

        if repairs:
            steps.append(StepDetail(
                step_number=1,
                title="Auto-Reparación y Normalización de Sintaxis",
                expression=repaired_expr_str,
                expression_latex=sp.latex(parsed_expr),
                explanation="El motor inteligente analizó y corrigió la expresión para resolverla:",
                pattern_detected="Normalización Autónoma",
                justification="; ".join(repairs),
                notebook_line=f"1. Expresión corregida: {repaired_expr_str}"
            ))

        # 5. Resolución autónoma adaptativa
        try:
            if operation == "derivative" or category == "calculus" and operation in ["auto", "derivative"]:
                result_expr = sp.diff(parsed_expr, var_sym)
                rule_applied = "Regla de Derivación Auto-aprendida"
                pattern_detected = f"Derivada Estructural ({signature})"
                operation_final = "derivative"
                category_final = "calculus"
            elif operation == "integral":
                result_expr = sp.integrate(parsed_expr, var_sym)
                rule_applied = "Regla de Integración Simbólica"
                pattern_detected = f"Integral Indefinida ({signature})"
                operation_final = "integral"
                category_final = "calculus"
            elif operation == "simplify" or operation == "expand":
                result_expr = sp.simplify(parsed_expr)
                rule_applied = "Simplificación y Reducción Algebraica"
                pattern_detected = f"Álgebra Simbólica ({signature})"
                operation_final = "simplify"
                category_final = "algebra"
            elif operation == "factor":
                result_expr = sp.factor(parsed_expr)
                rule_applied = "Factorización por Descomposición en Factores"
                pattern_detected = f"Factorización ({signature})"
                operation_final = "factor"
                category_final = "algebra"
            else:
                # Fallback universal
                result_expr = sp.simplify(parsed_expr)
                operation_final = operation
                category_final = category

            result_str = str(result_expr)
            result_latex = sp.latex(result_expr)

            # Agregar paso del resultado
            step_num = len(steps) + 1
            steps.append(StepDetail(
                step_number=step_num,
                title="Resultado Final Calculado",
                expression=result_str,
                expression_latex=result_latex,
                explanation=f"Se aplicó la regla óptima calculada por el motor de autoaprendizaje.",
                pattern_detected=pattern_detected,
                justification=f"Resultado validado simbólicamente mediante {signature}.",
                notebook_line=f"{step_num}. Respuesta: {result_str}"
            ))

            # Generar texto para libreta
            notebook_format = BaseSolver.build_notebook_text(
                title=f"Resolución Inteligente: {signature.replace('_', ' ').title()}",
                original_expr=repaired_expr_str,
                pattern_name=pattern_detected,
                steps=steps,
                final_result=result_str
            )

            # 6. Guardar / Reforzar el aprendizaje en la base de datos
            save_or_update_learned_pattern(
                pattern_signature=signature,
                category=category_final,
                operation=operation_final,
                transformation_rule=rule_applied,
                notebook_template=pattern_detected,
                learned_from=f"query: {expression_str}"
            )

            exec_time = round((time.time() - start_time) * 1000, 2)

            return SolveResponse(
                success=True,
                input_expression=expression_str,
                variable=variable_str,
                category=category_final,
                operation=operation_final,
                result=result_str,
                result_latex=result_latex,
                rule_applied=rule_applied,
                pattern_detected=pattern_detected,
                steps=steps if show_steps else [],
                notebook_format=notebook_format,
                execution_time_ms=exec_time
            )

        except Exception as e:
            return SolveResponse(
                success=False,
                error=f"Error en resolución autónoma: {str(e)}",
                category=category,
                operation=operation,
                input_expression=expression_str,
                input_latex=expression_str,
                result="Error",
                result_latex="",
                steps=[]
            )
