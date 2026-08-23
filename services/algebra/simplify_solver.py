import time
import sympy as sp
from services.base_solver import BaseSolver
from models.math_models import SolveResponse, CategoryEnum, OperationEnum


class SimplifySolver(BaseSolver):
    """
    Solucionador de Simplificación y Expansión con reconocimiento de patrones
    y formato estructurado para cuaderno escolar.
    """

    def solve(
        self,
        expression_str: str,
        variable_str: str = "x",
        operation_type: str = "simplify",
        show_steps: bool = True
    ) -> SolveResponse:
        start_time = time.time()
        self.reset_steps()

        try:
            expr = self.parse_expression(expression_str)
            input_latex = sp.latex(expr)

            pattern_detected = "Expansión de Productos Notables y Reducción de Términos Semejantes" if operation_type == "expand" else "Simplificación Algebraica"

            self.add_step(
                rule_name="Paso 1: Expresión Original",
                pattern="Expresión inicial",
                description="Se analiza la expresión para identificar productos notables, potencias y términos semejantes.",
                justification="Propiedades distributivas y leyes de exponentes.",
                expression=str(expr),
                latex_str=input_latex,
                notebook_line=f"1) Expresión inicial: {expr}"
            )

            expanded = sp.expand(expr)
            if show_steps and expanded != expr:
                self.add_step(
                    rule_name="Paso 2: Expansión de Productos y Potencias",
                    pattern="a*(b + c) = ab + ac | (a ± b)² = a² ± 2ab + b²",
                    description="Se desarrollan todos los paréntesis, productos y binomios.",
                    justification="Propiedad distributiva de la multiplicación respecto a la suma.",
                    expression=str(expanded),
                    latex_str=sp.latex(expanded),
                    notebook_line=f"2) Expandir términos: = {expanded}"
                )

            canceled = sp.cancel(expanded)
            if show_steps and canceled != expanded and expr.is_fraction():
                self.add_step(
                    rule_name="Paso 3: Cancelación de Factores Racionales",
                    pattern="P(x)/Q(x) -> p(x)/q(x)",
                    description="Se simplifican los factores comunes presentes en el numerador y denominador.",
                    justification="Propiedad de fracciones equivalentes.",
                    expression=str(canceled),
                    latex_str=sp.latex(canceled),
                    notebook_line=f"3) Cancelar factores comunes: = {canceled}"
                )

            if operation_type == "expand":
                final_result = expanded
                op_applied = OperationEnum.EXPAND.value
                rule_desc = "Reglas de Expansión Algebraica"
            else:
                final_result = sp.simplify(canceled)
                op_applied = OperationEnum.SIMPLIFY.value
                rule_desc = "Reglas de Simplificación Algebraica"

            result_latex = sp.latex(final_result)

            self.add_step(
                rule_name="Paso Final: Reducción de Términos Semejantes",
                pattern=f"Resultado = {final_result}",
                description="Se agrupan y suman los términos con iguales bases y exponentes.",
                justification="Reducción algebraica a su mínima expresión.",
                expression=str(final_result),
                latex_str=result_latex,
                notebook_line=f"Resultado: = {final_result}"
            )

            notebook_format = self.build_notebook_text(
                problem_title=f"Simplificación de {expression_str}",
                expression_str=expression_str,
                pattern_detected=pattern_detected,
                final_result_str=str(final_result)
            )

            elapsed_ms = round((time.time() - start_time) * 1000, 2)

            return SolveResponse(
                success=True,
                category=CategoryEnum.ALGEBRA.value,
                operation=op_applied,
                pattern_detected=pattern_detected,
                input_expression=expression_str,
                input_latex=input_latex,
                result=str(final_result),
                result_latex=result_latex,
                steps=self.steps,
                notebook_format=notebook_format,
                rule_applied=rule_desc,
                execution_time_ms=elapsed_ms
            )

        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            return SolveResponse(
                success=False,
                category=CategoryEnum.ALGEBRA.value,
                operation=OperationEnum.SIMPLIFY.value,
                input_expression=expression_str,
                input_latex=expression_str,
                result="",
                result_latex="",
                steps=self.steps,
                error=f"Error en simplificación: {str(e)}",
                execution_time_ms=elapsed_ms
            )
