import time
import sympy as sp
from services.base_solver import BaseSolver
from models.math_models import SolveResponse, CategoryEnum, OperationEnum


class EquationSolver(BaseSolver):
    """
    Solucionador de Ecuaciones Algebraicas con detección de patrones
    (lineal, cuadrática, discriminante) y formato estructurado para libreta de apuntes.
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

            if "=" in expression_str:
                parts = expression_str.split("=")
                if len(parts) != 2:
                    raise ValueError("La ecuación debe contener exactamente un signo '='.")
                lhs_expr = self.parse_expression(parts[0])
                rhs_expr = self.parse_expression(parts[1])
                equation_expr = lhs_expr - rhs_expr
                input_latex = f"{sp.latex(lhs_expr)} = {sp.latex(rhs_expr)}"
            else:
                equation_expr = self.parse_expression(expression_str)
                input_latex = f"{sp.latex(equation_expr)} = 0"

            self.add_step(
                rule_name="Paso 1: Ecuación en Forma Canónica",
                pattern="f(x) = 0",
                description=f"Se trasladan todos los términos al miembro izquierdo para igualar a cero respecto a '{variable_str}'.",
                justification="Propiedad uniforme de la igualdad (restar términos en ambos miembros).",
                expression=f"{equation_expr} = 0",
                latex_str=f"{sp.latex(equation_expr)} = 0",
                notebook_line=f"1) Igualar a cero: {equation_expr} = 0"
            )

            poly = sp.Poly(equation_expr, var) if equation_expr.is_polynomial(var) else None
            degree = poly.degree() if poly else None

            solutions = []
            if degree == 1:
                pattern_detected = "Ecuación Lineal de Primer Grado (ax + b = 0)"
                a = poly.coeff_monomial(var**1)
                b = poly.coeff_monomial(var**0)
                sol = -b / a
                solutions = [sol]

                if show_steps:
                    self.add_step(
                        rule_name="Paso 2: Identificar Coeficientes",
                        pattern="ax + b = 0",
                        description=f"Se identifican los coeficientes: a = {a} (coeficiente lineal), b = {b} (término independiente).",
                        justification="Estructura general de la recta / ecuación lineal.",
                        expression=f"a = {a}, b = {b}",
                        latex_str=f"a = {sp.latex(a)}, \\quad b = {sp.latex(b)}",
                        notebook_line=f"2) Coeficientes: a = {a}, b = {b}"
                    )
                    self.add_step(
                        rule_name="Paso 3: Despeje de la Incógnita",
                        pattern="x = -b / a",
                        description=f"Se resta {b} en ambos lados y se divide entre {a}: {variable_str} = -({b}) / ({a}) = {sol}.",
                        justification="Operaciones algebraicas inversas.",
                        expression=f"{variable_str} = {sol}",
                        latex_str=f"{variable_str} = \\frac{{-{sp.latex(b)}}}{{{sp.latex(a)}}} = {sp.latex(sol)}",
                        notebook_line=f"3) Despejar {variable_str}: {variable_str} = -({b})/({a}) = {sol}"
                    )

            elif degree == 2:
                pattern_detected = "Ecuación Cuadrática de Segundo Grado (ax² + bx + c = 0)"
                a = poly.coeff_monomial(var**2)
                b = poly.coeff_monomial(var**1)
                c = poly.coeff_monomial(var**0)
                discriminant = b**2 - 4 * a * c

                if show_steps:
                    self.add_step(
                        rule_name="Paso 2: Identificar Coeficientes",
                        pattern="ax² + bx + c = 0",
                        description=f"Forma canónica cuadrática:\na = {a} (coeficiente cuadrático)\nb = {b} (coeficiente lineal)\nc = {c} (término independiente)",
                        justification="Estructura general del polinomio de segundo grado.",
                        expression=f"a={a}, b={b}, c={c}",
                        latex_str=f"a = {sp.latex(a)}, \\quad b = {sp.latex(b)}, \\quad c = {sp.latex(c)}",
                        notebook_line=f"2) Coeficientes: a = {a}, b = {b}, c = {c}"
                    )

                    disc_type = "2 soluciones reales distintas" if discriminant > 0 else (
                        "1 solución real doble" if discriminant == 0 else "2 soluciones complejas conjugadas"
                    )
                    self.add_step(
                        rule_name="Paso 3: Cálculo del Discriminante (Δ)",
                        pattern="Δ = b² - 4ac",
                        description=f"Δ = ({b})² - 4({a})({c}) = {b**2} - {4*a*c} = {discriminant}.\nComo Δ {'> 0' if discriminant > 0 else ('= 0' if discriminant == 0 else '< 0')}, existen {disc_type}.",
                        justification="El signo del discriminante determina la naturaleza de las raíces.",
                        expression=f"Delta = {discriminant}",
                        latex_str=f"\\Delta = b^2 - 4ac = ({sp.latex(b)})^2 - 4({sp.latex(a)})({sp.latex(c)}) = {sp.latex(discriminant)}",
                        notebook_line=f"3) Discriminante: Δ = ({b})² - 4({a})({c}) = {discriminant} ({disc_type})"
                    )

                    sol1 = (-b + sp.sqrt(discriminant)) / (2 * a)
                    sol2 = (-b - sp.sqrt(discriminant)) / (2 * a)
                    solutions = [sol1, sol2] if sol1 != sol2 else [sol1]

                    self.add_step(
                        rule_name="Paso 4: Aplicar Fórmula General Cuadrática",
                        pattern="x = (-b ± √Δ) / (2a)",
                        description=f"Sustituir a = {a}, b = {b}, Δ = {discriminant} en la fórmula general.",
                        justification="Fórmula cuadrática de Bhaskara.",
                        expression=f"x = (-({b}) ± sqrt({discriminant})) / (2*{a})",
                        latex_str=f"{variable_str} = \\frac{{-({sp.latex(b)}) \\pm \\sqrt{{{sp.latex(discriminant)}}}}}{{2({sp.latex(a)})}}",
                        notebook_line=f"4) Fórmula General: {variable_str} = [-({b}) ± √({discriminant})] / (2*{a})"
                    )

            else:
                pattern_detected = f"Polinomio de grado {degree or 'general'}"
                solutions = sp.solve(equation_expr, var)
                if show_steps:
                    self.add_step(
                        rule_name="Paso 2: Resolución Simbólica de Raíces",
                        pattern="P(x) = 0",
                        description=f"Se factoriza y calculan los ceros algebraicos del polinomio.",
                        justification="Teorema fundamental del álgebra.",
                        expression=f"soluciones = {solutions}",
                        latex_str=f"\\text{{Raíces: }} {self.to_latex(solutions)}",
                        notebook_line=f"2) Raíces del polinomio: {solutions}"
                    )

            if not solutions:
                solutions = sp.solve(equation_expr, var)

            solutions_str = [str(s) for s in solutions]
            solutions_latex = ", ".join([f"{variable_str}_{i+1} = {sp.latex(s)}" for i, s in enumerate(solutions)])

            self.add_step(
                rule_name="Paso Final: Conjunto Solución",
                pattern="S = {x1, x2, ...}",
                description=f"Valores que satisfacen la ecuación original.",
                justification="Conjunto de soluciones algebraicas.",
                expression=f"S = {{{', '.join(solutions_str)}}}",
                latex_str=f"S = \\{{{', '.join([sp.latex(s) for s in solutions])}\\}}",
                notebook_line=f"Resultado: S = {{{', '.join(solutions_str)}}}"
            )

            notebook_format = self.build_notebook_text(
                problem_title=f"Resolución de la ecuación {expression_str}",
                expression_str=expression_str,
                pattern_detected=pattern_detected,
                final_result_str=f"Conjunto Solución S = {{{', '.join(solutions_str)}}}"
            )

            elapsed_ms = round((time.time() - start_time) * 1000, 2)

            return SolveResponse(
                success=True,
                category=CategoryEnum.ALGEBRA.value,
                operation=OperationEnum.EQUATION.value,
                pattern_detected=pattern_detected,
                input_expression=expression_str,
                input_latex=input_latex,
                result=solutions_str,
                result_latex=solutions_latex,
                steps=self.steps,
                notebook_format=notebook_format,
                rule_applied="Reglas de Resolución de Ecuaciones (Álgebra)",
                execution_time_ms=elapsed_ms
            )

        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            return SolveResponse(
                success=False,
                category=CategoryEnum.ALGEBRA.value,
                operation=OperationEnum.EQUATION.value,
                input_expression=expression_str,
                input_latex=expression_str,
                result="",
                result_latex="",
                steps=self.steps,
                error=f"Error al resolver la ecuación: {str(e)}",
                execution_time_ms=elapsed_ms
            )
