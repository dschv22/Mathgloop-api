import re
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
import sympy as sp
from services.base_solver import BaseSolver
from models.math_models import CategoryEnum, OperationEnum


class ClassificationResult(BaseModel):
    category: str = Field(..., description="Categoría detectada: calculus o algebra")
    operation: str = Field(..., description="Operación matemática recomendada")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Nivel de confianza de la clasificación (0.0 a 1.0)")
    pattern_description: str = Field(..., description="Justificación del patrón identificado")
    cleaned_expression: str = Field(..., description="Expresión matemática limpia")
    variable: str = Field(default="x", description="Variable principal identificada")
    evaluation_point: Optional[str] = Field(default=None, description="Punto de evaluación detectado")


class ProblemClassifier:
    """
    Motor Inteligente de Clasificación Automática de Problemas Matemáticos.
    Analiza la sintaxis, operadores, palabras clave y estructura algebraica
    para clasificar con precisión entre Cálculo y Álgebra.
    """

    DERIVATIVE_KEYWORDS = ["derivar", "derivada", "diff", "d/dx", "pendiente", "f'"]
    INTEGRAL_KEYWORDS = ["integrar", "integral", "antiderivada", "primitiva", "∫"]
    LIMIT_KEYWORDS = ["limite", "límite", "lim", "tiende", "->", "→"]
    EQUATION_KEYWORDS = ["resolver", "ecuacion", "ecuación", "despejar", "raices", "raíces"]
    FACTOR_KEYWORDS = ["factorizar", "factor", "descomponer"]
    SIMPLIFY_KEYWORDS = ["simplificar", "reducir", "expandir", "desarrollar"]

    @classmethod
    def classify(cls, query_str: str) -> ClassificationResult:
        """Clasifica automáticamente una consulta o expresión matemática."""
        if not query_str or not str(query_str).strip():
            raise ValueError("El texto a clasificar no puede estar vacío.")

        raw_text = str(query_str).strip()
        cleaned_expr, detected_var, detected_point = BaseSolver.clean_math_text(raw_text)
        var = detected_var or "x"
        lower_raw = raw_text.lower()

        # 1. Caso: Evaluación con punto (ej: "f(x)=2x, x=2" o "3x^2 para x=4")
        if detected_point is not None:
            return ClassificationResult(
                category=CategoryEnum.CALCULUS.value,
                operation="evaluation",
                confidence=0.98,
                pattern_description=f"Función matemática con punto de evaluación en {var} = {detected_point}.",
                cleaned_expression=cleaned_expr,
                variable=var,
                evaluation_point=detected_point
            )

        # 2. Detección por palabras clave explícitas
        for kw in cls.DERIVATIVE_KEYWORDS:
            if kw in lower_raw:
                return ClassificationResult(
                    category=CategoryEnum.CALCULUS.value,
                    operation=OperationEnum.DERIVATIVE.value,
                    confidence=0.95,
                    pattern_description="Se detectó solicitud explícita de cálculo diferencial (derivada).",
                    cleaned_expression=cleaned_expr,
                    variable=var
                )

        for kw in cls.INTEGRAL_KEYWORDS:
            if kw in lower_raw:
                return ClassificationResult(
                    category=CategoryEnum.CALCULUS.value,
                    operation=OperationEnum.INTEGRAL.value,
                    confidence=0.95,
                    pattern_description="Se detectó solicitud explícita de cálculo integral (antiderivada).",
                    cleaned_expression=cleaned_expr,
                    variable=var
                )

        for kw in cls.LIMIT_KEYWORDS:
            if kw in lower_raw:
                return ClassificationResult(
                    category=CategoryEnum.CALCULUS.value,
                    operation=OperationEnum.LIMIT.value,
                    confidence=0.95,
                    pattern_description="Se detectó solicitud explícita de cálculo de límites.",
                    cleaned_expression=cleaned_expr,
                    variable=var
                )

        for kw in cls.FACTOR_KEYWORDS:
            if kw in lower_raw:
                return ClassificationResult(
                    category=CategoryEnum.ALGEBRA.value,
                    operation=OperationEnum.FACTOR.value,
                    confidence=0.95,
                    pattern_description="Se detectó solicitud explícita de factorización algebraica.",
                    cleaned_expression=cleaned_expr,
                    variable=var
                )

        # 3. Detección por estructura matemática: Ecuación con '='
        if "=" in cleaned_expr and not cleaned_expr.startswith("f(") and not cleaned_expr.startswith("y="):
            return ClassificationResult(
                category=CategoryEnum.ALGEBRA.value,
                operation=OperationEnum.EQUATION.value,
                confidence=0.99,
                pattern_description="Ecuación algebraica con igualdad (búsqueda de raíces o despeje de incógnita).",
                cleaned_expression=cleaned_expr,
                variable=var
            )

        # 4. Análisis simbólico con SymPy
        try:
            parsed = sp.parse_expr(cleaned_expr, transformations=BaseSolver.TRANSFORMATIONS)
            
            # Si contiene funciones trascendentes trigonométricas / logarítmicas
            if any(parsed.has(cls_func) for cls_func in [sp.sin, sp.cos, sp.tan, sp.exp, sp.log]):
                return ClassificationResult(
                    category=CategoryEnum.CALCULUS.value,
                    operation=OperationEnum.DERIVATIVE.value,
                    confidence=0.85,
                    pattern_description="Función trascendente (trigonométrica, exponencial o logarítmica) para cálculo diferencial.",
                    cleaned_expression=cleaned_expr,
                    variable=var
                )

            # Si es polinomio cuadrático con diferencia de cuadrados o producto notable
            if parsed.is_polynomial(sp.Symbol(var)):
                poly = sp.Poly(parsed, sp.Symbol(var))
                deg = poly.degree()
                if deg == 2:
                    return ClassificationResult(
                        category=CategoryEnum.ALGEBRA.value,
                        operation=OperationEnum.FACTOR.value,
                        confidence=0.80,
                        pattern_description="Polinomio cuadrático (posible factorización o estudio de raíces).",
                        cleaned_expression=cleaned_expr,
                        variable=var
                    )

        except Exception:
            pass

        # 5. Fallback por defecto: Simplificación algebraica
        return ClassificationResult(
            category=CategoryEnum.ALGEBRA.value,
            operation=OperationEnum.SIMPLIFY.value,
            confidence=0.75,
            pattern_description="Expresión algebraica general para reducción y simplificación de términos.",
            cleaned_expression=cleaned_expr,
            variable=var
        )
