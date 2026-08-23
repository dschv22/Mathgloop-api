import time
import sympy as sp
from services.base_solver import BaseSolver
from models.math_models import SolveResponse, CategoryEnum, OperationEnum


class LimitSolver(BaseSolver):
    """
    Solucionador de Límites con reconocimiento de indeterminaciones y formato para cuaderno.
    """

    def solve(
        self,
        expression_str: str,
        variable_str: str = "x",
        point_str: str = "0",
        direction: str = "+-",
        show_steps: bool = True
    ) -> SolveResponse:
        start_time = time.time()
        self.reset_steps()

        try:
            var = sp.Symbol(variable_str)
            expr = self.parse_expression(expression_str)
            input_latex = sp.latex(expr)

            # Parsear punto
            point_cleaned = point_str.strip().lower()
            if point_cleaned in ["oo", "inf", "infinity", "+oo"]:
                point_val = sp.oo
                point_latex = "\\infty"
            elif point_cleaned in ["-oo", "-inf", "-infinity"]:
                point_val = -sp.oo
                point_latex = "-\\infty"
            else:
                point_val = self.parse_expression(point_str)
                point_latex = sp.latex(point_val)

            dir_str = "+" if direction == "+" else ("-" if direction == "-" else "+-")
            dir_symbol = "^+" if direction == "+" else ("^-" if direction == "-" else "")
            limit_notation_latex = f"\\lim_{{{variable_str} \\to {point_latex}{dir_symbol}}} \\left({input_latex}\\right)"

            pattern_detected = f"Evaluación de límite cuando {variable_str} tiende a {point_str}"

            self.add_step(
                rule_name="Planteamiento del Límite",
                pattern=f"lim_{{{variable_str} -> {point_str}}} f({variable_str})",
                description=f"Se escribe el límite formal de la función f({variable_str}) cuando la variable se aproxima a {point_str}.",
                justification="Definición formal de límite.",
                expression=f"lim({variable_str} -> {point_str}) [{expr}]",
                latex_str=limit_notation_latex,
                notebook_line=f"Calcular: lim_{{{variable_str} -> {point_str}}} ({expr})"
            )

            # Paso 1: Sustitución directa
            is_indeterminate = False
            try:
                direct_sub = expr.subs(var, point_val)
                if direct_sub.has(sp.nan) or direct_sub.has(sp.zoo) or (expr.is_fraction() and sp.denom(expr).subs(var, point_val) == 0):
                    is_indeterminate = True
                    num_sub = sp.numer(expr).subs(var, point_val) if expr.is_fraction() else None
                    den_sub = sp.denom(expr).subs(var, point_val) if expr.is_fraction() else None
                    
                    if num_sub == 0 and den_sub == 0:
                        indet_type = "0/0"
                        pattern_detected = "Forma Indeterminada 0/0 (Requiere Factorización / L'Hôpital)"
                    else:
                        indet_type = "k/0 (División por cero)"
                        pattern_detected = "Límite infinito / asíntota vertical"

                    self.add_step(
                        rule_name="Paso 1: Sustitución Directa (Indeterminación)",
                        pattern=f"f({point_str}) = {indet_type}",
                        description=f"Al reemplazar {variable_str} = {point_str}, resulta la forma indeterminada [{indet_type}]. Por tanto, no se puede calcular directamente y se debe transformar algebraicamente.",
                        justification="Propiedades de continuidad y límites indeterminados.",
                        expression=f"f({point_str}) = {indet_type}",
                        latex_str=f"f({point_latex}) \\to \\left[\\frac{{0}}{{0}}\\right]",
                        notebook_line=f"1) Sustitución directa: f({point_str}) = [{indet_type}] (Indeterminado)"
                    )
                else:
                    self.add_step(
                        rule_name="Paso 1: Sustitución Directa",
                        pattern=f"lim_{{x->a}} f(x) = f(a)",
                        description=f"La función es continua en {variable_str} = {point_str}. Se evalúa directamente.",
                        justification="Teorema de sustitución para funciones continuas.",
                        expression=f"f({point_str}) = {direct_sub}",
                        latex_str=f"f({point_latex}) = {sp.latex(direct_sub)}",
                        notebook_line=f"1) Sustitución directa: f({point_str}) = {direct_sub}"
                    )
            except Exception:
                is_indeterminate = True

            # Paso 2: Resolución algebraica / L'Hopital
            if is_indeterminate and show_steps:
                simplified_expr = sp.cancel(expr)
                if simplified_expr != expr:
                    self.add_step(
                        rule_name="Paso 2: Factorización y Cancelación",
                        pattern="f(x)/g(x) = (x-a)*p(x) / ((x-a)*q(x)) -> p(x)/q(x)",
                        description=f"Se factorizan el numerador y denominador para cancelar el factor nulo ({variable_str} - {point_str}) que genera la indeterminación.",
                        justification="Simplificación de expresiones racionales.",
                        expression=f"Expresión equivalente = {simplified_expr}",
                        latex_str=sp.latex(simplified_expr),
                        notebook_line=f"2) Factorizar y simplificar: = lim ({simplified_expr})"
                    )
                elif expr.is_fraction():
                    num_diff = sp.diff(sp.numer(expr), var)
                    den_diff = sp.diff(sp.denom(expr), var)
                    self.add_step(
                        rule_name="Paso 2: Regla de L'Hôpital",
                        pattern="lim [f(x)/g(x)] = lim [f'(x)/g'(x)]",
                        description=f"Se deriva el numerador d/d{variable_str}[{sp.numer(expr)}] = {num_diff} y el denominador d/d{variable_str}[{sp.denom(expr)}] = {den_diff}.",
                        justification="Teorema de la regla de L'Hôpital para formas 0/0.",
                        expression=f"({num_diff}) / ({den_diff})",
                        latex_str=f"\\lim \\frac{{{sp.latex(num_diff)}}}{{{sp.latex(den_diff)}}}",
                        notebook_line=f"2) Aplicar L'Hôpital: lim (({sp.numer(expr)})' / ({sp.denom(expr)})') = lim ({num_diff} / {den_diff})"
                    )

            # Paso 3: Resultado final
            if dir_str == "+-":
                limit_result = sp.limit(expr, var, point_val)
            else:
                limit_result = sp.limit(expr, var, point_val, dir=dir_str)

            result_latex = sp.latex(limit_result)

            self.add_step(
                rule_name="Paso 3: Evaluación Final",
                pattern=f"Límite = {limit_result}",
                description=f"Se evalúa la expresión simplificada en {variable_str} = {point_str}.",
                justification="Resultado final del límite.",
                expression=str(limit_result),
                latex_str=f"{limit_notation_latex} = {result_latex}",
                notebook_line=f"3) Resultado: = {limit_result}"
            )

            notebook_format = self.build_notebook_text(
                problem_title=f"Límite cuando {variable_str} -> {point_str} de {expression_str}",
                expression_str=expression_str,
                pattern_detected=pattern_detected,
                final_result_str=f"Límite = {limit_result}"
            )

            elapsed_ms = round((time.time() - start_time) * 1000, 2)

            return SolveResponse(
                success=True,
                category=CategoryEnum.CALCULUS.value,
                operation=OperationEnum.LIMIT.value,
                pattern_detected=pattern_detected,
                input_expression=expression_str,
                input_latex=input_latex,
                result=str(limit_result),
                result_latex=result_latex,
                steps=self.steps,
                notebook_format=notebook_format,
                rule_applied="Reglas de Límites y Continuidad",
                execution_time_ms=elapsed_ms
            )

        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            return SolveResponse(
                success=False,
                category=CategoryEnum.CALCULUS.value,
                operation=OperationEnum.LIMIT.value,
                input_expression=expression_str,
                input_latex=expression_str,
                result="",
                result_latex="",
                steps=self.steps,
                error=f"Error al calcular el límite: {str(e)}",
                execution_time_ms=elapsed_ms
            )
