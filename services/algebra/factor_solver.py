import time
import sympy as sp
from services.base_solver import BaseSolver
from models.math_models import SolveResponse, CategoryEnum, OperationEnum


class FactorSolver(BaseSolver):
    """
    Solucionador de Factorización con reconocimiento de patrones
    (diferencia de cuadrados, trinomio, factor común) y formato de libreta para el cuaderno.
    """

    def solve(
        self,
        expression_str: str,
        variable_str: str = "x",
        show_steps: bool = True
    ) -> SolveResponse:
        start_time = time.time()
        self.reset_steps()

        try:
            var = sp.Symbol(variable_str)
            expr = self.parse_expression(expression_str)
            input_latex = sp.latex(expr)

            factored = sp.factor(expr)
            factored_latex = sp.latex(factored)

            # Detectar patrón de factorización
            pattern_detected = "Factorización algebraica"
            if expr.is_polynomial(var):
                poly = sp.Poly(expr, var)
                deg = poly.degree()
                coeffs = poly.all_coeffs()
                if deg == 2 and len(coeffs) == 2 and poly.coeff_monomial(var**1) == 0:
                    pattern_detected = "Diferencia de Cuadrados: a² - b² = (a - b)(a + b)"
                elif deg == 2:
                    pattern_detected = "Trinomio Cuadrático: x² + bx + c = (x + p)(x + q)"
                elif deg > 2:
                    pattern_detected = f"Factorización de Polinomio de Grado {deg}"
            else:
                pattern_detected = "Extracción de Factor Común"

            self.add_step(
                rule_name="Paso 1: Identificación del Patrón",
                pattern=pattern_detected,
                description=f"Se analiza la estructura algebraica de la expresión {expr} para seleccionar la técnica adecuada.",
                justification="Propiedades de productos notables y factorización.",
                expression=str(expr),
                latex_str=input_latex,
                notebook_line=f"1) Expresión: {expr}  [Patrón: {pattern_detected}]"
            )

            if show_steps:
                if "Diferencia de Cuadrados" in pattern_detected:
                    self.add_step(
                        rule_name="Paso 2: Aplicar Diferencia de Cuadrados",
                        pattern="a² - b² = (a - b)(a + b)",
                        description="Se extrae la raíz cuadrada de cada término y se expresa como producto de la suma por la diferencia.",
                        justification="Identidad de binomios conjugados.",
                        expression=f"{expr} = {factored}",
                        latex_str=f"{input_latex} = {factored_latex}",
                        notebook_line=f"2) Binomios conjugados: = {factored}"
                    )
                elif "Trinomio" in pattern_detected:
                    self.add_step(
                        rule_name="Paso 2: Factorizar el Trinomio",
                        pattern="x² + (p+q)x + p*q = (x + p)(x + q)",
                        description="Se buscan dos números cuyo producto sea el término independiente y cuya suma sea el coeficiente lineal.",
                        justification="Descomposición en factores lineales.",
                        expression=f"{expr} = {factored}",
                        latex_str=f"{input_latex} = {factored_latex}",
                        notebook_line=f"2) Factores lineales: = {factored}"
                    )
                else:
                    self.add_step(
                        rule_name="Paso 2: Descomposición en Factores Irreducibles",
                        pattern="P(x) = f1(x) * f2(x) * ...",
                        description="Se extraen los factores comunes y se reduce a factores algebraicos primos.",
                        justification="Teorema de factorización única en polinomios.",
                        expression=f"{expr} = {factored}",
                        latex_str=f"{input_latex} = {factored_latex}",
                        notebook_line=f"2) Descomposición: = {factored}"
                    )

            self.add_step(
                rule_name="Paso Final: Forma Factorizada",
                pattern=f"Forma Factorizada = {factored}",
                description="Expresión equivalente en producto de factores.",
                justification="Mínima expresión factorizada.",
                expression=str(factored),
                latex_str=factored_latex,
                notebook_line=f"Resultado: {factored}"
            )

            notebook_format = self.build_notebook_text(
                problem_title=f"Factorizar la expresión {expression_str}",
                expression_str=expression_str,
                pattern_detected=pattern_detected,
                final_result_str=str(factored)
            )

            elapsed_ms = round((time.time() - start_time) * 1000, 2)

            return SolveResponse(
                success=True,
                category=CategoryEnum.ALGEBRA.value,
                operation=OperationEnum.FACTOR.value,
                pattern_detected=pattern_detected,
                input_expression=expression_str,
                input_latex=input_latex,
                result=str(factored),
                result_latex=factored_latex,
                steps=self.steps,
                notebook_format=notebook_format,
                rule_applied="Reglas de Factorización Algebraica",
                execution_time_ms=elapsed_ms
            )

        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            return SolveResponse(
                success=False,
                category=CategoryEnum.ALGEBRA.value,
                operation=OperationEnum.FACTOR.value,
                input_expression=expression_str,
                input_latex=expression_str,
                result="",
                result_latex="",
                steps=self.steps,
                error=f"Error en factorización: {str(e)}",
                execution_time_ms=elapsed_ms
            )
