import re
from typing import Tuple, Optional


class ExpressionAutoCompleter:
    """
    Motor Autónomo de Auto-Reparación y Auto-Completado de Expresiones Matemáticas.
    Corrige sintaxis ambigua, balancea paréntesis, traduce nombres en español e
    infiere parámetros omitidos por el usuario de forma inteligente.
    """

    SPANISH_REPLACEMENTS = [
        (r'\bseno\b', 'sin'),
        (r'\bsen\b', 'sin'),
        (r'\btangente\b', 'tan'),
        (r'\btg\b', 'tan'),
        (r'\bcotangente\b', 'cot'),
        (r'\bctg\b', 'cot'),
        (r'\bcotg\b', 'cot'),
        (r'\braiz\b', 'sqrt'),
        (r'\braíz\b', 'sqrt'),
        (r'\bln\b', 'log'),
        (r'\barcsen\b', 'asin'),
        (r'\barccos\b', 'acos'),
        (r'\barctan\b', 'atan'),
        (r'\barctg\b', 'atan'),
    ]

    @classmethod
    def auto_repair(cls, raw_expr: str) -> Tuple[str, list]:
        """
        Analiza y repara automáticamente la expresión matemática.
        Devuelve (expresion_reparada, lista_de_mejoras_aplicadas).
        """
        if not raw_expr:
            return "", []

        expr = raw_expr.strip()
        repairs = []

        # 1. Limpiar caracteres invisibles o raros de teclados móviles
        clean_expr = expr.replace('×', '*').replace('÷', '/').replace('–', '-').replace('—', '-')
        if clean_expr != expr:
            repairs.append("Normalización de símbolos de teclado móvil (×, ÷, –)")
            expr = clean_expr

        # 2. Traducir funciones en español
        for pattern, replacement in cls.SPANISH_REPLACEMENTS:
            if re.search(pattern, expr, flags=re.IGNORECASE):
                expr = re.sub(pattern, replacement, expr, flags=re.IGNORECASE)
                repairs.append(f"Auto-traducción de función en español a estándar ({replacement})")

        # 3. Reemplazar e^x por exp(x) cuando sea aplicable
        if re.search(r'\be\s*\^\s*([a-zA-Z0-9_]+)', expr):
            expr = re.sub(r'\be\s*\^\s*([a-zA-Z0-9_]+)', r'exp(\1)', expr)
            repairs.append("Conversión de número e exponencial a exp(...)")

        # 4. Multiplicación implícita número-variable (ej: 2x -> 2*x, 5y -> 5*y)
        expr_before = expr
        expr = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', expr)
        if expr != expr_before:
            repairs.append("Auto-inserción de multiplicación implícita (ej: 2x -> 2*x)")

        # 5. Multiplicación implícita número-paréntesis (ej: 3(x+1) -> 3*(x+1))
        expr_before = expr
        expr = re.sub(r'(\d)\s*\(', r'\1*(', expr)

        # 5b. Variable seguida de paréntesis: ej: x(x+1) -> x*(x+1), pero preservando f(x), g(x), sin(x), etc.
        KNOWN_FUNCS = {'f', 'g', 'h', 'y', 'u', 'v', 'p', 'q', 'sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'log', 'ln', 'exp', 'sqrt', 'asin', 'acos', 'atan'}
        
        def handle_paren_mult(match):
            word = match.group(1)
            if word.lower() in KNOWN_FUNCS:
                return f"{word}("
            return f"{word}*("

        expr = re.sub(r'\b([a-zA-Z]+)\s*\(', handle_paren_mult, expr)
        if expr != expr_before:
            repairs.append("Auto-inserción de multiplicación con paréntesis (ej: 3(x+1) -> 3*(x+1))")

        # 6. Multiplicación entre paréntesis consecutivos (ej: (x+1)(x-2) -> (x+1)*(x-2))
        expr_before = expr
        expr = re.sub(r'\)\s*\(', r')*(', expr)
        if expr != expr_before:
            repairs.append("Auto-inserción de multiplicación entre binomios (x+1)(x-2)")

        # 7. Multiplicación entre variable individual y función (ej: x sin(x) -> x*sin(x))
        COMMAND_WORDS = {'derivar', 'integrar', 'calcular', 'resolver', 'simplificar', 'factorizar', 'limite', 'límite', 'evaluar', 'diff'}
        KNOWN_MATH_FUNCS = {'sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'log', 'ln', 'exp', 'sqrt', 'asin', 'acos', 'atan'}
        
        def handle_func_mult(match):
            prefix = match.group(1)
            fn = match.group(2)
            if fn.lower() in KNOWN_MATH_FUNCS and prefix.lower() not in COMMAND_WORDS:
                return f"{prefix}*{fn}("
            return match.group(0)

        expr = re.sub(r'\b([a-zA-Z0-9_]+)\s+([a-zA-Z]+)\(', handle_func_mult, expr)

        # 8. Balanceo autónomo de paréntesis
        open_count = expr.count('(')
        close_count = expr.count(')')
        if open_count > close_count:
            diff = open_count - close_count
            expr = expr + (')' * diff)
            repairs.append(f"Auto-balanceo: se completaron {diff} paréntesis de cierre faltantes")
        elif close_count > open_count:
            diff = close_count - open_count
            expr = ('(' * diff) + expr
            repairs.append(f"Auto-balanceo: se completaron {diff} paréntesis de apertura faltantes")

        return expr, repairs
