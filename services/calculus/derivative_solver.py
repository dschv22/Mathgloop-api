import time
from typing import List, Optional
import sympy as sp
from services.base_solver import BaseSolver
from models.math_models import SolveResponse, CategoryEnum, OperationEnum


class DerivativeSolver(BaseSolver):
    """
    Solucionador de Derivadas con detección de patrones matemáticos
    y transcripción estructurada para cuaderno escolar / universitario.
    """

    def solve(
        self,
        expression_str: str,
        variable_str: str = "x",
        order: int = 1,
        evaluation_point: Optional[str] = None,
        show_steps: bool = True
    ) -> SolveResponse:
        start_time = time.time()
        self.reset_steps()

        try:
            # Extraer función y punto si vienen en el texto (ej: "f(x) = 2x, x=2")
            cleaned_text, detected_var, detected_point = self.clean_math_text(expression_str)
            if detected_var and variable_str == "x":
                variable_str = detected_var
            if detected_point and evaluation_point is None:
                evaluation_point = detected_point

            var = sp.Symbol(variable_str)
            expr = self.parse_expression(cleaned_text)
            input_latex = sp.latex(expr)

            # Reconocimiento de patrón principal
            pattern_detected = self._detect_main_pattern(expr, var)
            if evaluation_point is not None:
                pattern_detected += f" y evaluación en {variable_str} = {evaluation_point}"

            # Paso 1: Planteamiento
            if order == 1:
                notation_latex = f"\\frac{{d}}{{d{variable_str}}}\\left[{input_latex}\\right]"
            else:
                notation_latex = f"\\frac{{d^{{{order}}}}}{{d{variable_str}^{{{order}}}}}\\left[{input_latex}\\right]"

            self.add_step(
                rule_name="Planteamiento de la Derivada",
                pattern=f"d^{order}/d{variable_str}^{order} [f({variable_str})]",
                description=f"Se escribe la función f({variable_str}) = {expr} y se plantea la derivada de orden {order} respecto a '{variable_str}'.",
                justification="Notación de Leibniz para derivadas.",
                expression=f"f^({order})({variable_str}) = d/d{variable_str} [{expr}]",
                latex_str=notation_latex,
                notebook_line=f"Sea f({variable_str}) = {expr}. Hallar f'({variable_str}):"
            )

            current_expr = expr
            for current_order in range(1, order + 1):
                if order > 1:
                    self.add_step(
                        rule_name=f"Derivada de Orden {current_order}",
                        pattern=f"d/d{variable_str} [f^({current_order-1})({variable_str})]",
                        description=f"Calculando derivada #{current_order} sobre la expresión actual.",
                        justification="Derivación sucesiva.",
                        expression=str(current_expr),
                        latex_str=sp.latex(current_expr),
                        notebook_line=f"Derivada de orden {current_order}: d/d{variable_str}({current_expr})"
                    )

                if show_steps:
                    self._generate_derivative_steps(current_expr, var)

                current_expr = sp.diff(current_expr, var)

            # Simplificación final
            final_result = sp.simplify(current_expr)
            result_latex = sp.latex(final_result)

            self.add_step(
                rule_name="Resultado Simplificado",
                pattern="Reducción de términos semejantes",
                description="Se suman o cancelan términos semejantes para obtener la derivada final.",
                justification="Propiedades algebraicas de simplificación.",
                expression=str(final_result),
                latex_str=result_latex,
                notebook_line=f"Resultado: f'({variable_str}) = {final_result}"
            )

            # Si hay un punto de evaluación x = a
            evaluated_val = None
            if evaluation_point is not None:
                pt_sym = self.parse_expression(evaluation_point)
                evaluated_val = final_result.subs(var, pt_sym)
                eval_latex = sp.latex(evaluated_val)

                self.add_step(
                    rule_name="Evaluación de la Derivada en el Punto",
                    pattern=f"f'({evaluation_point})",
                    description=f"Se sustituye {variable_str} = {evaluation_point} en la función derivada f'({variable_str}) = {final_result}.",
                    justification="Valor numérico de la pendiente de la recta tangente en el punto.",
                    expression=f"f'({evaluation_point}) = {evaluated_val}",
                    latex_str=f"f'\\left({sp.latex(pt_sym)}\\right) = {eval_latex}",
                    notebook_line=f"f'({evaluation_point}) = {final_result.subs(var, pt_sym)} = {evaluated_val}"
                )

                final_display_res = f"f'({variable_str}) = {final_result} | f'({evaluation_point}) = {evaluated_val}"
                final_display_latex = f"f'({variable_str}) = {result_latex}, \\quad f'({sp.latex(pt_sym)}) = {eval_latex}"
            else:
                final_display_res = str(final_result)
                final_display_latex = result_latex

            # Generar texto para el cuaderno
            notebook_format = self.build_notebook_text(
                problem_title=f"Derivada de orden {order} de f({variable_str}) = {cleaned_text}" + (f" en {variable_str} = {evaluation_point}" if evaluation_point else ""),
                expression_str=expression_str,
                pattern_detected=pattern_detected,
                final_result_str=final_display_res
            )

            elapsed_ms = round((time.time() - start_time) * 1000, 2)

            return SolveResponse(
                success=True,
                category=CategoryEnum.CALCULUS.value,
                operation=OperationEnum.DERIVATIVE.value,
                pattern_detected=pattern_detected,
                input_expression=expression_str,
                input_latex=input_latex,
                result=final_display_res,
                result_latex=final_display_latex,
                steps=self.steps,
                notebook_format=notebook_format,
                rule_applied="Reglas de Derivación (Cálculo Diferencial)",
                execution_time_ms=elapsed_ms
            )

        except Exception as e:
            elapsed_ms = round((time.time() - start_time) * 1000, 2)
            return SolveResponse(
                success=False,
                category=CategoryEnum.CALCULUS.value,
                operation=OperationEnum.DERIVATIVE.value,
                input_expression=expression_str,
                input_latex=expression_str,
                result="",
                result_latex="",
                steps=self.steps,
                error=f"Error en derivación: {str(e)}",
                execution_time_ms=elapsed_ms
            )

    def _detect_main_pattern(self, expr: sp.Expr, var: sp.Symbol) -> str:
        """Identifica el patrón algebraico/calculus fundamental de la función."""
        if expr.is_Add:
            return f"Suma de términos polinómicos/algebraicos: d/d{var.name}[u + v + ...] = u' + v' + ..."
        elif expr.is_Mul:
            coeff, rest = expr.as_coeff_Mul()
            if coeff != 1 and not rest.is_Mul:
                return f"Múltiplo constante: d/d{var.name}[c * f({var.name})] = c * f'({var.name})"
            return f"Regla del producto: d/d{var.name}[u * v] = u'*v + u*v'"
        elif expr.is_Pow:
            return f"Potencia / Exponencial: d/d{var.name}[u^n] = n * u^(n-1) * u'"
        elif isinstance(expr, (sp.sin, sp.cos, sp.tan)):
            return f"Función trigonométrica compuesta: d/d{var.name}[{expr.func.__name__}(u)] = {expr.func.__name__}'(u) * u'"
        elif isinstance(expr, sp.exp):
            return f"Función exponencial: d/d{var.name}[e^u] = e^u * u'"
        elif isinstance(expr, sp.log):
            return f"Función logarítmica: d/d{var.name}[ln(u)] = (1/u) * u'"
        return "Regla general de cálculo diferencial"

    def _generate_derivative_steps(self, expr: sp.Expr, var: sp.Symbol):
        """Desglosa las reglas aplicadas término a término."""
        if expr.is_Add:
            terms = expr.as_ordered_terms()
            self.add_step(
                rule_name="Regla de la Suma y Diferencia",
                pattern=f"d/d{var.name}[f ± g] = d/d{var.name}[f] ± d/d{var.name}[g]",
                description=f"La derivada de una suma es la suma de las derivadas de cada término por separado ({len(terms)} términos).",
                justification="Linealidad del operador derivada.",
                expression=" + ".join([f"d/d{var.name}[{t}]" for t in terms]),
                latex_str=" + ".join([f"\\frac{{d}}{{d{var.name}}}\\left({sp.latex(t)}\\right)" for t in terms]),
                notebook_line=f"= " + " + ".join([f"({t})'" for t in terms])
            )
            for t in terms:
                self._explain_single_term(t, var)
            return

        if expr.is_Mul:
            coeff, non_coeff = expr.as_coeff_Mul()
            if coeff != 1:
                self.add_step(
                    rule_name="Regla del Múltiplo Constante",
                    pattern=f"d/d{var.name}[c * f({var.name})] = c * d/d{var.name}[f({var.name})]",
                    description=f"Se extrae la constante {coeff} fuera de la derivada para derivar solo la parte variable.",
                    justification="Propiedad de homogeneidad del operador derivada.",
                    expression=f"{coeff} * d/d{var.name}[{non_coeff}]",
                    latex_str=f"{sp.latex(coeff)} \\cdot \\frac{{d}}{{d{var.name}}}\\left({sp.latex(non_coeff)}\\right)",
                    notebook_line=f"= {coeff} * ({non_coeff})'"
                )
                self._explain_single_term(non_coeff, var)
                return

        self._explain_single_term(expr, var)

    def _explain_single_term(self, term: sp.Expr, var: sp.Symbol):
        """Desglosa la regla para un término individual con explicación pedagógica."""
        # 1. Constante pura
        if not term.has(var):
            self.add_step(
                rule_name="Regla de la Constante",
                pattern=f"d/d{var.name}[c] = 0",
                description=f"La constante {term} no depende de '{var.name}', por lo que su derivada es 0.",
                justification="La razón de cambio de cualquier valor constante es cero.",
                expression=f"d/d{var.name}[{term}] = 0",
                latex_str=f"\\frac{{d}}{{d{var.name}}}\\left({sp.latex(term)}\\right) = 0",
                notebook_line=f"d/d{var.name}({term}) = 0"
            )
            return

        # 2. Variable lineal simple: x
        if term == var:
            self.add_step(
                rule_name="Derivada de la Variable Lineal",
                pattern=f"d/d{var.name}[{var.name}] = 1",
                description=f"La derivada de la variable independiente '{var.name}' respecto a sí misma es 1.",
                justification="Pendiente de la recta identidad y = x es igual a 1.",
                expression=f"d/d{var.name}[{var.name}] = 1",
                latex_str=f"\\frac{{d}}{{d{var.name}}}\\left({var.name}\\right) = 1",
                notebook_line=f"({var.name})' = 1"
            )
            return

        # 3. Múltiplo lineal: c * x
        if term.is_Mul:
            coeff, rest = term.as_coeff_Mul()
            if rest == var:
                self.add_step(
                    rule_name="Regla del Término Lineal",
                    pattern=f"d/d{var.name}[c * {var.name}] = c",
                    description=f"Para {term}, se conserva el coeficiente constante {coeff} y la derivada de '{var.name}' es 1: {coeff} * (1) = {coeff}.",
                    justification="Múltiplo constante aplicado a variable lineal.",
                    expression=f"d/d{var.name}[{term}] = {coeff}",
                    latex_str=f"\\frac{{d}}{{d{var.name}}}\\left({sp.latex(term)}\\right) = {sp.latex(coeff)}",
                    notebook_line=f"({term})' = {coeff} * (1) = {coeff}"
                )
                return
            elif rest.is_Pow and rest.base == var:
                # c * x^n
                n = rest.exp
                der = coeff * n * (var ** (n - 1))
                self.add_step(
                    rule_name="Regla de la Potencia con Coeficiente",
                    pattern=f"d/d{var.name}[c * {var.name}^n] = c * n * {var.name}^(n - 1)",
                    description=f"Para {term}: se multiplica el coeficiente {coeff} por el exponente {n} ({coeff} * {n} = {coeff * n}) y se reduce el exponente en 1 ({n} - 1 = {n - 1}).",
                    justification="Combinación de regla del múltiplo constante y regla de la potencia.",
                    expression=f"d/d{var.name}[{term}] = {der}",
                    latex_str=f"\\frac{{d}}{{d{var.name}}}\\left({sp.latex(term)}\\right) = {sp.latex(coeff)} \\cdot {sp.latex(n)} {var.name}^{{{sp.latex(n-1)}}} = {sp.latex(der)}",
                    notebook_line=f"({term})' = {coeff} * ({n}*{var.name}^{n-1}) = {der}"
                )
                return

        # 4. Potencia simple: x^n
        if term.is_Pow and term.base == var:
            n = term.exp
            der = n * (var ** (n - 1))
            self.add_step(
                rule_name="Regla de la Potencia",
                pattern=f"d/d{var.name}[{var.name}^n] = n * {var.name}^(n - 1)",
                description=f"Para {term}, se baja el exponente {n} a multiplicar y se le resta 1 al exponente ({n} - 1 = {n-1}).",
                justification="Teorema fundamental de derivación polinómica.",
                expression=f"d/d{var.name}[{term}] = {der}",
                latex_str=f"\\frac{{d}}{{d{var.name}}}\\left({sp.latex(term)}\\right) = {sp.latex(n)} {var.name}^{{{sp.latex(n-1)}}} = {sp.latex(der)}",
                notebook_line=f"({term})' = {n} * {var.name}^({n}-1) = {der}"
            )
            return

        # 5. Funciones trascendentes estándar
        if isinstance(term, (sp.sin, sp.cos, sp.tan, sp.exp, sp.log)):
            arg = term.args[0]
            der_sym = sp.diff(term, var)
            func_name = term.func.__name__
            if arg == var:
                self.add_step(
                    rule_name=f"Derivada Estándar ({func_name})",
                    pattern=f"d/d{var.name}[{func_name}({var.name})]",
                    description=f"Derivada directa de la función trascendente básica {func_name}({var.name}).",
                    justification="Tabla de derivadas elementales.",
                    expression=f"d/d{var.name}[{term}] = {der_sym}",
                    latex_str=f"\\frac{{d}}{{d{var.name}}}\\left({sp.latex(term)}\\right) = {sp.latex(der_sym)}",
                    notebook_line=f"({term})' = {der_sym}"
                )
            else:
                inner_der = sp.diff(arg, var)
                self.add_step(
                    rule_name="Regla de la Cadena (Función Compuesta)",
                    pattern=f"d/d{var.name}[f(g({var.name}))] = f'(g({var.name})) * g'({var.name})",
                    description=f"1) Derivar la función exterior: {func_name}'({arg})\n2) Multiplicar por la derivada del argumento interior: d/d{var.name}[{arg}] = {inner_der}.",
                    justification="Teorema de la regla de la cadena para funciones compuestas.",
                    expression=f"d/d{var.name}[{term}] = {der_sym}",
                    latex_str=f"\\frac{{d}}{{d{var.name}}}\\left({sp.latex(term)}\\right) = {sp.latex(der_sym)}",
                    notebook_line=f"({term})' = {func_name}'({arg}) * ({arg})' = {der_sym}"
                )
            return

        der = sp.diff(term, var)
        self.add_step(
            rule_name="Regla General de Derivación",
            pattern=f"d/d{var.name}[{term}]",
            description=f"Se calcula la derivada del término {term}.",
            justification="Reglas de diferenciación simbólica.",
            expression=f"d/d{var.name}[{term}] = {der}",
            latex_str=f"\\frac{{d}}{{d{var.name}}}\\left({sp.latex(term)}\\right) = {sp.latex(der)}",
            notebook_line=f"({term})' = {der}"
        )
