import time
from typing import Optional
import sympy as sp
from services.base_solver import BaseSolver
from models.math_models import SolveResponse, CategoryEnum, OperationEnum


class IntegralSolver(BaseSolver):
    """
    Solucionador de Integrales con detección de patrones y formateo para cuaderno.
    """

    def solve(
        self,
        expression_str: str,
        variable_str: str = "x",
        lower_bound: Optional[str] = None,
        upper_bound: Optional[str] = None,
        show_steps: bool = True
    ) -> SolveResponse:
        start_time = time.time()
        self.reset_steps()

        try:
            var = sp.Symbol(variable_str)
            expr = self.parse_expression(expression_str)
            input_latex = sp.latex(expr)
            is_definite = lower_bound is not None and upper_bound is not None

            # Detectar patrón
            if is_definite:
                pattern_detected = f"Integral Definida: Teorema Fundamental del Cálculo en [{lower_bound}, {upper_bound}]"
            elif expr.is_Add:
                pattern_detected = f"Integral de suma de polinomios/términos: ∫(u + v)d{variable_str} = ∫u d{variable_str} + ∫v d{variable_str}"
            elif expr.is_Pow:
                pattern_detected = f"Regla de la potencia para integración: ∫{variable_str}^n d{variable_str} = {variable_str}^(n+1)/(n+1) + C"
            else:
                pattern_detected = f"Integral estándar o inmediata respecto a {variable_str}"

            if is_definite:
                a_sym = self.parse_expression(lower_bound)
                b_sym = self.parse_expression(upper_bound)
                integral_latex = f"\\int_{{{sp.latex(a_sym)}}}^{{{sp.latex(b_sym)}}} \\left({input_latex}\\right) d{variable_str}"
                
                self.add_step(
                    rule_name="Planteamiento de Integral Definida",
                    pattern="∫_a^b f(x) dx",
                    description=f"Se plantea la integral evaluada en el intervalo cerrado [{lower_bound}, {upper_bound}].",
                    justification="Definición de integral de Riemann.",
                    expression=f"I = Integral[{expr}, ({variable_str}, {lower_bound}, {upper_bound})]",
                    latex_str=integral_latex,
                    notebook_line=f"I = ∫_{{{lower_bound}}}^{{{upper_bound}}} ({expr}) d{variable_str}"
                )
            else:
                integral_latex = f"\\int \\left({input_latex}\\right) d{variable_str}"
                self.add_step(
                    rule_name="Planteamiento de Integral Indefinida",
                    pattern="∫ f(x) dx = F(x) + C",
                    description=f"Se busca la familia de funciones primitivas (antiderivada general).",
                    justification="Definición de antiderivada general.",
                    expression=f"I = Integral[{expr}, {variable_str}]",
                    latex_str=integral_latex,
                    notebook_line=f"I = ∫ ({expr}) d{variable_str}"
                )

            antiderivative = sp.integrate(expr, var)
            antiderivative_latex = sp.latex(antiderivative)

            if show_steps:
                self._generate_integration_steps(expr, var)

            if is_definite:
                f_b = antiderivative.subs(var, b_sym)
                f_a = antiderivative.subs(var, a_sym)
                definite_result = sp.simplify(f_b - f_a)

                self.add_step(
                    rule_name="Antiderivada Primitiva F(x)",
                    pattern=f"F({variable_str}) = ∫ f({variable_str}) d{variable_str}",
                    description=f"Función primitiva obtenida: F({variable_str}) = {antiderivative}.",
                    justification="Cálculo de la primitiva antes de evaluar los límites.",
                    expression=f"F({variable_str}) = {antiderivative}",
                    latex_str=f"F({variable_str}) = {antiderivative_latex}",
                    notebook_line=f"F({variable_str}) = {antiderivative}"
                )

                self.add_step(
                    rule_name="Teorema Fundamental del Cálculo",
                    pattern="[F(x)]_a^b = F(b) - F(a)",
                    description=f"Evaluar en el límite superior b = {upper_bound} y restar la evaluación en el límite inferior a = {lower_bound}.\nF({upper_bound}) = {sp.simplify(f_b)}\nF({lower_bound}) = {sp.simplify(f_a)}",
                    justification="Segundo Teorema Fundamental del Cálculo (Regla de Barrow).",
                    expression=f"[{antiderivative}]_{lower_bound}^{upper_bound} = ({f_b}) - ({f_a}) = {definite_result}",
                    latex_str=f"\\left[ {antiderivative_latex} \\right]_{{{sp.latex(a_sym)}}}^{{{sp.latex(b_sym)}}} = \\left({sp.latex(sp.simplify(f_b))}\\right) - \\left({sp.latex(sp.simplify(f_a))}\\right) = {sp.latex(definite_result)}",
                    notebook_line=f"= [{antiderivative}]_{lower_bound}^{upper_bound} = ({sp.simplify(f_b)}) - ({sp.simplify(f_a)}) = {definite_result}"
                )

                final_result_str = str(definite_result)
                final_result_latex = sp.latex(definite_result)
                rule_name_applied = "Integral Definida (Teorema Fundamental del Cálculo)"
            else:
                final_result_str = f"{antiderivative} + C"
                final_result_latex = f"{antiderivative_latex} + C"
                rule_name_applied = "Reglas de Integración Indefinida"

                self.add_step(
                    rule_name="Adición de Constante de Integración",
                    pattern="F(x) + C",
                    description="Se agrega la constante arbitraria C por tratarse de una integral indefinida.",
                    justification="Todas las funciones que difieren por una constante tienen la misma derivada.",
                    expression=final_result_str,
                    latex_str=final_result_latex,
                    notebook_line=f"= {antiderivative} + C"
                )

            # Generar texto de libreta para cuaderno
            notebook_format = self.build_notebook_text(
                problem_title=f"Integración de f({variable_str}) = {expression_str}",
                expression_str=expression_str,
                pattern_detected=pattern_detected,
                final_result_str=final_result_str
            )

            elapsed_ms = round((time.time() - start_time) * 1000, 2)

            return SolveResponse(
                success=True,
                category=CategoryEnum.CALCULUS.value,
                operation=OperationEnum.INTEGRAL.value,
                pattern_detected=pattern_detected,
                input_expression=expression_str,
                input_latex=input_latex,
                result=final_result_str,
                result_latex=final_result_latex,
                steps=self.steps,
                notebook_format=notebook_format,
                rule_applied=rule_name_applied,
                execution_time_ms=elapsed_ms
            )

        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            return SolveResponse(
                success=False,
                category=CategoryEnum.CALCULUS.value,
                operation=OperationEnum.INTEGRAL.value,
                input_expression=expression_str,
                input_latex=expression_str,
                result="",
                result_latex="",
                steps=self.steps,
                error=f"Error en integración: {str(e)}",
                execution_time_ms=elapsed_ms
            )

    def _generate_integration_steps(self, expr: sp.Expr, var: sp.Symbol):
        """Genera los pasos de integración según la estructura algebraica."""
        if expr.is_Add:
            terms = expr.as_ordered_terms()
            self.add_step(
                rule_name="Regla de la Suma (Linealidad)",
                pattern=f"∫(f + g) d{var.name} = ∫f d{var.name} + ∫g d{var.name}",
                description=f"Se distribuye el símbolo integral en cada uno de los {len(terms)} sumandos.",
                justification="Propiedad de linealidad de la integral indefinida.",
                expression=" + ".join([f"∫({t}) d{var.name}" for t in terms]),
                latex_str=" + ".join([f"\\int \\left({sp.latex(t)}\\right) d{var.name}" for t in terms]),
                notebook_line=f"= " + " + ".join([f"∫({t}) d{var.name}" for t in terms])
            )
            for t in terms:
                self._explain_single_term(t, var)
            return

        self._explain_single_term(expr, var)

    def _explain_single_term(self, term: sp.Expr, var: sp.Symbol):
        """Desglosa la regla de integración para un término."""
        if not term.has(var):
            self.add_step(
                rule_name="Integral de una Constante",
                pattern=f"∫ c d{var.name} = c * {var.name}",
                description=f"La integral de la constante {term} es {term}*{var.name}.",
                justification="Propiedad fundamental de constantes.",
                expression=f"∫({term}) d{var.name} = {term}*{var.name}",
                latex_str=f"\\int \\left({sp.latex(term)}\\right) d{var.name} = {sp.latex(term)} {var.name}",
                notebook_line=f"• ∫({term}) d{var.name} = {term}*{var.name}"
            )
            return

        if term == var:
            self.add_step(
                rule_name="Regla de la Potencia (n=1)",
                pattern=f"∫ {var.name} d{var.name} = ({var.name}^2)/2",
                description=f"Se suma 1 al exponente (1+1=2) y se divide entre el nuevo exponente 2.",
                justification="Fórmula de potencia básica.",
                expression=f"∫({var.name}) d{var.name} = ({var.name}^2)/2",
                latex_str=f"\\int {var.name} \\, d{var.name} = \\frac{{{var.name}^2}}{{2}}",
                notebook_line=f"• ∫({var.name}) d{var.name} = ({var.name}^2)/2"
            )
            return

        if term.is_Pow and term.base == var:
            n = term.exp
            if n == -1:
                self.add_step(
                    rule_name="Integral Logarítmica",
                    pattern=f"∫ (1/{var.name}) d{var.name} = ln|{var.name}|",
                    description=f"Caso especial con exponente -1: la integral es el logaritmo natural.",
                    justification="Definición de función logaritmo natural como integral.",
                    expression=f"∫(1/{var.name}) d{var.name} = ln|{var.name}|",
                    latex_str=f"\\int \\frac{{1}}{{{var.name}}} \\, d{var.name} = \\ln|{var.name}|",
                    notebook_line=f"• ∫(1/{var.name}) d{var.name} = ln|{var.name}|"
                )
            else:
                new_exp = n + 1
                res = (var ** new_exp) / new_exp
                self.add_step(
                    rule_name="Regla de la Potencia para Integrales",
                    pattern=f"∫ {var.name}^n d{var.name} = ({var.name}^(n+1))/(n+1)",
                    description=f"Para {term}: exponente nuevo = {n} + 1 = {new_exp}. Se divide entre {new_exp}.",
                    justification="Regla general de potencias (n ≠ -1).",
                    expression=f"∫({term}) d{var.name} = {res}",
                    latex_str=f"\\int {sp.latex(term)} \\, d{var.name} = \\frac{{{var.name}^{{{sp.latex(new_exp)}}}}}{{{sp.latex(new_exp)}}}",
                    notebook_line=f"• ∫({term}) d{var.name} = ({var.name}^{new_exp})/{new_exp}"
                )
            return

        integ = sp.integrate(term, var)
        self.add_step(
            rule_name="Integración Estándar",
            pattern=f"∫ ({term}) d{var.name}",
            description=f"Antiderivada directa de {term}.",
            justification="Tabla de integrales inmediatas.",
            expression=f"∫({term}) d{var.name} = {integ}",
            latex_str=f"\\int \\left({sp.latex(term)}\\right) d{var.name} = {sp.latex(integ)}",
            notebook_line=f"• ∫({term}) d{var.name} = {integ}"
        )
