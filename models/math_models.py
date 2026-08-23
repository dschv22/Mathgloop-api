from enum import Enum
from typing import List, Optional, Any, Dict, Union
from pydantic import BaseModel, Field


class CategoryEnum(str, Enum):
    CALCULUS = "calculus"
    ALGEBRA = "algebra"
    AUTO = "auto"


class OperationEnum(str, Enum):
    # Calculus
    DERIVATIVE = "derivative"
    INTEGRAL = "integral"
    LIMIT = "limit"
    
    # Algebra
    EQUATION = "equation"
    SIMPLIFY = "simplify"
    FACTOR = "factor"
    EXPAND = "expand"
    
    # General
    AUTO = "auto"


class StepDetail(BaseModel):
    step_number: int = Field(..., description="Número secuencial del paso")
    rule_name: str = Field(..., description="Nombre de la regla matemática aplicada")
    pattern: Optional[str] = Field(default=None, description="Patrón matemático detectado (ej: 'd/dx[x^n] = n*x^(n-1)', 'a^2 - b^2', 'Δ = b^2 - 4ac')")
    description: str = Field(..., description="Explicación pedagógica paso a paso")
    justification: Optional[str] = Field(default=None, description="Justificación teórica o propiedad matemática")
    expression: str = Field(..., description="Expresión matemática resultante en texto")
    latex: str = Field(..., description="Expresión matemática en formato LaTeX")
    notebook_line: Optional[str] = Field(default=None, description="Línea exacta formateada para copiar en el cuaderno")


class SolveRequest(BaseModel):
    expression: str = Field(..., description="Expresión matemática (ej. '3*x^2 + 5*x', 'x^2 - 5*x + 6 = 0', 'sin(x)*cos(x)')", example="3*x^2 + 5*x - 4")
    category: CategoryEnum = Field(default=CategoryEnum.AUTO, description="Categoría del problema: calculus, algebra, o auto para autodetección")
    operation: OperationEnum = Field(default=OperationEnum.AUTO, description="Operación deseada: derivative, integral, limit, equation, simplify, factor")
    variable: str = Field(default="x", description="Variable principal con respecto a la cual resolver", example="x")
    
    # Parámetros opcionales para cálculo
    order: Optional[int] = Field(default=1, description="Orden de la derivada (1 = primera derivada, 2 = segunda, etc.)")
    limit_point: Optional[str] = Field(default=None, description="Punto al que tiende la variable en un límite (ej. '0', 'oo', '2')")
    limit_direction: Optional[str] = Field(default="+", description="Dirección del límite: '+' (derecha), '-' (izquierda), '+-' (ambos lados)")
    lower_bound: Optional[str] = Field(default=None, description="Límite inferior para integral definida")
    upper_bound: Optional[str] = Field(default=None, description="Límite superior para integral definida")
    
    # Opciones de salida
    show_steps: bool = Field(default=True, description="Si es True, incluye el desglose de pasos y reglas aplicadas")


class DerivativeRequest(BaseModel):
    expression: str = Field(..., description="Función a derivar", example="3*x^3 - 5*x^2 + 2*x - 7")
    variable: str = Field(default="x", description="Variable respecto a la cual derivar")
    order: int = Field(default=1, ge=1, le=10, description="Orden de la derivada")
    show_steps: bool = Field(default=True, description="Incluir pasos detallados")


class IntegralRequest(BaseModel):
    expression: str = Field(..., description="Función a integrar", example="3*x^2 + 2*x + 1")
    variable: str = Field(default="x", description="Variable respecto a la cual integrar")
    lower_bound: Optional[str] = Field(default=None, description="Límite inferior (opcional, para integral definida)", example="0")
    upper_bound: Optional[str] = Field(default=None, description="Límite superior (opcional, para integral definida)", example="2")
    show_steps: bool = Field(default=True, description="Incluir pasos detallados")


class LimitRequest(BaseModel):
    expression: str = Field(..., description="Función a evaluar en el límite", example="(x^2 - 4) / (x - 2)")
    variable: str = Field(default="x", description="Variable del límite")
    point: str = Field(default="0", description="Punto hacia donde tiende la variable (ej: '2', 'oo', '-oo')", example="2")
    direction: str = Field(default="+-", description="Dirección ('+', '-', '+-')")
    show_steps: bool = Field(default=True, description="Incluir pasos detallados")


class EquationRequest(BaseModel):
    expression: str = Field(..., description="Ecuación a resolver (ej. 'x^2 - 5*x + 6 = 0' o '2*x + 5 = 15')", example="x^2 - 5*x + 6 = 0")
    variable: str = Field(default="x", description="Variable a despejar")
    show_steps: bool = Field(default=True, description="Incluir pasos detallados")


class SimplifyRequest(BaseModel):
    expression: str = Field(..., description="Expresión a simplificar", example="(x + 1)^2 - (x - 1)^2")
    show_steps: bool = Field(default=True, description="Incluir pasos detallados")


class FactorRequest(BaseModel):
    expression: str = Field(..., description="Expresión a factorizar", example="x^2 - 9")
    show_steps: bool = Field(default=True, description="Incluir pasos detallados")


class SolveResponse(BaseModel):
    success: bool = Field(..., description="Indica si la resolución fue exitosa")
    category: str = Field(..., description="Categoría aplicada (calculus o algebra)")
    operation: str = Field(..., description="Operación ejecutada")
    pattern_detected: Optional[str] = Field(default=None, description="Patrón matemático principal identificado")
    input_expression: str = Field(..., description="Expresión original ingresada")
    input_latex: str = Field(..., description="Expresión original en formato LaTeX")
    result: Any = Field(..., description="Resultado en texto o lista de soluciones")
    result_latex: str = Field(..., description="Resultado en formato LaTeX")
    steps: List[StepDetail] = Field(default_factory=list, description="Lista ordenada de pasos explicativos")
    notebook_format: Optional[str] = Field(default=None, description="Formato exacto y estructurado listo para copiar en el cuaderno del estudiante")
    rule_applied: Optional[str] = Field(default=None, description="Regla principal aplicada")
    execution_time_ms: Optional[float] = Field(default=None, description="Tiempo de ejecución en milisegundos")
    error: Optional[str] = Field(default=None, description="Mensaje de error si la resolución falló")


class RuleInfo(BaseModel):
    name: str = Field(..., description="Nombre de la regla")
    category: str = Field(..., description="Categoría (calculus, algebra o auto)")
    description: str = Field(..., description="Descripción pedagógica")
    rule_id: Optional[str] = Field(default=None, description="Identificador único")
    operation: Optional[str] = Field(default=None, description="Operación asociada")
    latex_formula: Optional[str] = Field(default=None, description="Fórmula en LaTeX")
    example: Optional[str] = Field(default=None, description="Ejemplo de uso")
