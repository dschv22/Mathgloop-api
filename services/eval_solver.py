import time
from typing import Optional, Tuple
import sympy as sp
from services.base_solver import BaseSolver
from models.math_models import SolveResponse, CategoryEnum, OperationEnum


class EvalSolver(BaseSolver):
    """
    Solucionador Universal de Evaluación de Funciones y Consultas Libres.
    Maneja entradas como:
      - f(x) = 2x, x=2
      - f(x) = 3x^2 - 5x + 4; x = 1
      - evaluar 2x + 5 en x=3
    Calcula tanto el valor de la función f(a) como su derivada f'(a).
    """

    def solve(
        self,
        expression_str: str,
        variable_str: str = "x",
        evaluation_point: Optional[str] = None,
        show_steps: bool = True
    ) -> SolveResponse:
        start_time = time.time()
        self.reset_steps()

        try:
            cleaned_text, detected_var, detected_point = self.clean_math_text(expression_str)
            if detected_var and variable_str == "x":
                variable_str = detected_var
            if detected_point and evaluation_point is None:
                evaluation_point = detected_point

            var = sp.Symbol(variable_str)
            expr = self.parse_expression(cleaned_text)
            input_latex = sp.latex(expr)

            # Si no hay punto de evaluación, tomamos x=0 o simplemente simplificamos
            if evaluation_point is None:
                evaluation_point = "0"

            pt_sym = self.parse_expression(evaluation_point)
            pt_latex = sp.latex(pt_sym)

            pattern_detected = f"Evaluación de función f({variable_str}) en {variable_str} = {evaluation_point}"

            # Paso 1: Planteamiento
            self.add_step(
                rule_name="Paso 1: Planteamiento de la Función",
                pattern=f"f({variable_str}) = {expr}",
                description=f"Se define la función matemática f({variable_str}) = {expr} a evaluar en {variable_str} = {evaluation_point}.",
                justification="Definición de función explícita.",
                expression=f"f({variable_str}) = {expr}",
                latex_str=f"f({variable_str}) = {input_latex}",
                notebook_line=f"1) Sea f({variable_str}) = {expr}. Evaluar en {variable_str} = {evaluation_point}:"
            )

            # Paso 2: Sustitución en f(x)
            f_val = expr.subs(var, pt_sym)
            f_val_simp = sp.simplify(f_val)
            f_val_latex = sp.latex(f_val_simp)

            self.add_step(
                rule_name="Paso 2: Sustitución Directa f(a)",
                pattern=f"f({evaluation_point}) = f({variable_str}) |_{{{variable_str}={evaluation_point}}}",
                description=f"Se reemplaza cada ocurrencia de '{variable_str}' por {evaluation_point} en la expresión.",
                justification="Evaluación de valor numérico en una función.",
                expression=f"f({evaluation_point}) = {expr.subs(var, pt_sym)} = {f_val_simp}",
                latex_str=f"f({pt_latex}) = {f_val_latex}",
                notebook_line=f"2) f({evaluation_point}) = {f_val_simp}"
            )

            # Paso 3: Derivada y pendiente f'(a)
            f_prime = sp.diff(expr, var)
            f_prime_val = f_prime.subs(var, pt_sym)
            f_prime_val_simp = sp.simplify(f_prime_val)

            self.add_step(
                rule_name="Paso 3: Derivada y Razón de Cambio f'(a)",
                pattern=f"f'({variable_str}) = d/d{variable_str}[f({variable_str})]",
                description=f"La derivada es f'({variable_str}) = {f_prime}. Evaluada en {variable_str} = {evaluation_point} da f'({evaluation_point}) = {f_prime_val_simp}.",
                justification="Pendiente de la recta tangente en el punto.",
                expression=f"f'({variable_str}) = {f_prime} -> f'({evaluation_point}) = {f_prime_val_simp}",
                latex_str=f"f'({variable_str}) = {sp.latex(f_prime)}, \\quad f'({pt_latex}) = {sp.latex(f_prime_val_simp)}",
                notebook_line=f"3) f'({variable_str}) = {f_prime} => f'({evaluation_point}) = {f_prime_val_simp}"
            )

            final_res_str = f"f({evaluation_point}) = {f_val_simp} | f'({evaluation_point}) = {f_prime_val_simp}"
            final_res_latex = f"f({pt_latex}) = {f_val_latex}, \\quad f'({pt_latex}) = {sp.latex(f_prime_val_simp)}"

            # Formato de libreta para cuaderno
            notebook_format = self.build_notebook_text(
                problem_title=f"Evaluación de f({variable_str}) = {cleaned_text} en {variable_str} = {evaluation_point}",
                expression_str=expression_str,
                pattern_detected=pattern_detected,
                final_result_str=final_res_str
            )

            elapsed_ms = round((time.time() - start_time) * 1000, 2)

            return SolveResponse(
                success=True,
                category=CategoryEnum.CALCULUS.value,
                operation="evaluation",
                pattern_detected=pattern_detected,
                input_expression=expression_str,
                input_latex=input_latex,
                result=final_res_str,
                result_latex=final_res_latex,
                steps=self.steps,
                notebook_format=notebook_format,
                rule_applied="Evaluación de Funciones y Cálculo Diferencial",
                execution_time_ms=elapsed_ms
            )

        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            return SolveResponse(
                success=False,
                category=CategoryEnum.CALCULUS.value,
                operation="evaluation",
                input_expression=expression_str,
                input_latex=expression_str,
                result="",
                result_latex="",
                steps=self.steps,
                error=f"Error en evaluación de función: {str(e)}",
                execution_time_ms=elapsed_ms
            )
