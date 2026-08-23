from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class HistoryItemResponse(BaseModel):
    id: int = Field(..., description="ID único de la consulta")
    user_id: int = Field(..., description="ID del usuario que realizó la consulta")
    expression: str = Field(..., description="Expresión matemática original ingresada")
    category: str = Field(..., description="Categoría (calculus o algebra)")
    operation: str = Field(..., description="Operación ejecutada")
    result: str = Field(..., description="Resultado obtenido")
    result_latex: Optional[str] = Field(default=None, description="Resultado en formato LaTeX")
    pattern_detected: Optional[str] = Field(default=None, description="Patrón matemático detectado")
    execution_time_ms: Optional[float] = Field(default=None, description="Tiempo de ejecución en milisegundos")
    created_at: str = Field(..., description="Fecha y hora de la consulta")


class HistoryListResponse(BaseModel):
    total_records: int = Field(..., description="Número de registros devueltos")
    items: List[HistoryItemResponse] = Field(default_factory=list, description="Lista de consultas realizadas")


class UserStatsResponse(BaseModel):
    user_id: int = Field(..., description="ID del usuario")
    total_queries: int = Field(..., description="Total de problemas matemáticos resueltos")
    average_execution_time_ms: float = Field(..., description="Tiempo promedio de resolución en ms")
    queries_by_category: Dict[str, int] = Field(default_factory=dict, description="Desglose de problemas por categoría")
    queries_by_operation: Dict[str, int] = Field(default_factory=dict, description="Desglose por operación matemática")


class ClassificationRequest(BaseModel):
    query: str = Field(..., description="Expresión matemática o enunciado a clasificar", example="derivar f(x) = 3*x^2 - 5*x")
