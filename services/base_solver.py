from abc import ABC, abstractmethod
from typing import List, Any, Optional, Tuple
import re
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)
from models.math_models import StepDetail, SolveResponse


class BaseSolver(ABC):
    """
    Clase base para todos los solucionadores de reglas matemáticas.
    Proporciona utilidades para parsear expresiones de forma segura,
    generar LaTeX y construir la lista de pasos explicativos.
    """

    TRANSFORMATIONS = standard_transformations + (
        implicit_multiplication_application,
        convert_xor,
    )

    def __init__(self):
        self.steps: List[StepDetail] = []
        self._step_counter: int = 1

    def reset_steps(self):
        self.steps = []
        self._step_counter = 1

    def add_step(
        self,
        rule_name: str,
        description: str,
        expression: Any,
        latex_str: Optional[str] = None,
        pattern: Optional[str] = None,
        justification: Optional[str] = None,
        notebook_line: Optional[str] = None,
    ) -> StepDetail:
        """
        Registra un paso en la secuencia de resolución con patrón y formato de libreta.
        """
        expr_text = str(expression)
        if latex_str is None:
            if hasattr(expression, "__sympy__") or isinstance(expression, (sp.Basic, sp.Matrix)):
                latex_str = sp.latex(expression)
            else:
                latex_str = str(expression)

        if notebook_line is None:
            notebook_line = f"Paso {self._step_counter}: {expr_text}   [{rule_name}]"

        step = StepDetail(
            step_number=self._step_counter,
            rule_name=rule_name,
            pattern=pattern,
            description=description,
            justification=justification,
            expression=expr_text,
            latex=latex_str,
            notebook_line=notebook_line,
        )
        self.steps.append(step)
        self._step_counter += 1
        return step

    def build_notebook_text(
        self,
        problem_title: str,
        expression_str: str,
        pattern_detected: str,
        final_result_str: str
    ) -> str:
        """
        Genera una transcripción lista para copiar directamente en un cuaderno de apuntes.
        """
        border = "=" * 60
        sub_border = "-" * 60
        lines = [
            border,
            f"EJERCICIO: {problem_title}",
            f"EXPRESION INICIAL: {expression_str}",
            f"PATRON MATEMATICO DETECTADO: {pattern_detected}",
            border,
            "DESARROLLO PASO A PASO PARA COPIAR AL CUADERNO:",
            sub_border
        ]

        for step in self.steps:
            lines.append(f"[PASO {step.step_number}] {step.rule_name.upper()}")
            if step.pattern:
                lines.append(f"   * Patron / Formula: {step.pattern}")
            lines.append(f"   * Explicacion:      {step.description}")
            if step.justification:
                lines.append(f"   * Justificacion:    {step.justification}")
            if step.notebook_line:
                lines.append(f"   * Escribir:         {step.notebook_line}")
            lines.append("")

        res_box_width = max(len(final_result_str) + 20, 36)
        top_box = "+" + "-" * res_box_width + "+"
        mid_box = f"|   RESPUESTA FINAL: {final_result_str}".ljust(res_box_width + 1) + "|"
        bot_box = "+" + "-" * res_box_width + "+"

        lines.extend([
            sub_border,
            "RESULTADO FINAL (RECUADRAR EN EL CUADERNO):",
            top_box,
            mid_box,
            bot_box,
            border
        ])

        return "\n".join(lines)

    @staticmethod
    def clean_math_text(expr_str: str) -> Tuple[str, Optional[str], Optional[str]]:
        """
        Limpia expresiones en lenguaje natural y extrae la función, variable y punto de evaluación si existen.
        Ejemplos:
          - "f(x) = 2x, x=2" -> ("2*x", "x", "2")
          - "f(x) = 3x^2 + 5; x = 4" -> ("3*x^2 + 5", "x", "4")
          - "y = 2x + 1" -> ("2*x + 1", "x", None)
          - "2x + 5 = 15" -> ("2*x + 5 = 15", "x", None) (ecuación)
        """
        if not expr_str or not str(expr_str).strip():
            raise ValueError("La expresión no puede estar vacía.")

        text = str(expr_str).strip()
        # Tomar solo la primera línea en caso de que hayan pegado mensajes de error multilínea
        text = text.split('\n')[0].strip()
        # Limpiar punto y coma final
        text = text.rstrip(";").rstrip(",").strip()

        eval_var = None
        eval_point = None

        # 1. Buscar si viene con punto de evaluación separado por coma, punto y coma o 'en' / 'para' / 'donde'
        # Ej: "f(x) = 2x, x=2" o "3x^2, x=2" o "2x para x=3"
        point_pattern = r"(?:,|;|en|para|donde|\bwith\b)\s*([a-zA-Z])\s*=\s*([+-]?\d+(?:\.\d+)?|[a-zA-Z0-9_\^\*/+-]+)"
        match_point = re.search(point_pattern, text, re.IGNORECASE)
        if match_point:
            eval_var = match_point.group(1)
            eval_point = match_point.group(2).strip()
            # Remover la parte del punto del texto principal de la función
            text = text[:match_point.start()].strip()

        # 2. Si empieza con notación de función tipo "f(x) = ...", "g(t) = ...", "y = ..."
        func_prefix_pattern = r"^[a-zA-Z]\s*\(\s*([a-zA-Z])\s*\)\s*=\s*(.*)$"
        match_func = re.match(func_prefix_pattern, text)
        if match_func:
            func_var = match_func.group(1)
            func_body = match_func.group(2).strip()
            if not eval_var:
                eval_var = func_var
            text = func_body
        else:
            # Caso "y = ..."
            y_prefix_pattern = r"^y\s*=\s*(.*)$"
            match_y = re.match(y_prefix_pattern, text, re.IGNORECASE)
            if match_y:
                text = match_y.group(1).strip()

        # Limpiar caracteres especiales de teclado
        text = text.replace("·", "*").replace("×", "*").replace("÷", "/")

        return text, eval_var, eval_point

    def parse_expression(self, expr_str: str) -> sp.Expr:
        """
        Parsea de forma robusta una expresión matemática en texto a un objeto SymPy.
        Aplica auto-reparación inteligente para paréntesis faltantes, productos implícitos y funciones en español.
        """
        from services.repair_engine import ExpressionAutoCompleter
        repaired, _ = ExpressionAutoCompleter.auto_repair(expr_str)
        cleaned, _, _ = self.clean_math_text(repaired)

        try:
            parsed = parse_expr(
                cleaned,
                transformations=self.TRANSFORMATIONS,
                evaluate=False
            )
            return parsed
        except Exception as e:
            try:
                return parse_expr(cleaned, transformations=self.TRANSFORMATIONS)
            except Exception:
                raise ValueError(f"Error al interpretar la expresión matemática '{expr_str}': {str(e)}")

    def to_latex(self, expr: Any) -> str:
        """Convierte una expresión o lista a formato LaTeX."""
        if isinstance(expr, list):
            return "[" + ", ".join(sp.latex(x) if isinstance(x, sp.Basic) else str(x) for x in expr) + "]"
        if isinstance(expr, (sp.Basic, sp.Matrix)):
            return sp.latex(expr)
        return str(expr)

    @abstractmethod
    def solve(self, **kwargs) -> SolveResponse:
        """Método abstracto que cada solucionador de reglas debe implementar."""
        pass
