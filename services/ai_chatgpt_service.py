import os
import json
import time
from typing import Optional, Dict, Any, List
from openai import OpenAI
from models.math_models import SolveResponse, StepDetail


class ChatGPTService:
    """
    Servicio de Inteligencia Artificial Avanzada con ChatGPT (OpenAI GPT-4o / GPT-4o-mini).
    Proporciona comprensión profunda de lenguaje natural, resolución de problemas
    verbales/aplicados, explicación pedagógica y fallback inteligente para toda la API.
    """

    SYSTEM_PROMPT = """Eres el motor de Inteligencia Artificial y Tutor Pedagógico de MathGloop.
Tu misión es comprender con máxima precisión cualquier problema matemático (cálculo, álgebra, geometría, problemas verbales en español o inglés, física matemática).

Cuando se te solicite resolver un problema, DEBES responder OBLIGATORIAMENTE en formato JSON con la siguiente estructura exacta:
{
  "success": true,
  "category": "calculus" | "algebra" | "word_problem" | "geometry" | "general",
  "operation": "derivative" | "integral" | "limit" | "equation" | "simplify" | "factor" | "reasoning",
  "pattern_detected": "Nombre del patrón matemático (ej: Regla de la Cadena, Ecuación Cuadrática, Problema de Optimización)",
  "input_expression": "Expresión o enunciado limpio",
  "input_latex": "Enunciado o función en formato LaTeX",
  "result": "Respuesta final concisa",
  "result_latex": "Respuesta final en formato LaTeX",
  "rule_applied": "Regla teórica o teorema principal aplicado",
  "steps": [
    {
      "step_number": 1,
      "rule_name": "Nombre del paso",
      "pattern": "Fórmula o patrón del paso",
      "description": "Explicación clara y didáctica para el estudiante",
      "justification": "Propiedad matemática o justificación",
      "expression": "Expresión resultante en este paso",
      "latex": "Expresión en LaTeX",
      "notebook_line": "Línea exacta formateada para escribir en el cuaderno"
    }
  ],
  "notebook_format": "Texto completo y ordenado con recuadro final listo para copiar al cuaderno"
}
Responde ÚNICAMENTE con el objeto JSON válido, sin bloques de código markdown ni texto adicional.
"""

    @classmethod
    def get_client(cls) -> Optional[OpenAI]:
        """Obtiene la instancia del cliente OpenAI si existe la API Key configurada."""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key.strip() in ["", "tu_openai_api_key_aqui", "none"]:
            return None
        try:
            return OpenAI(api_key=api_key.strip())
        except Exception:
            return None

    @classmethod
    def is_available(cls) -> bool:
        """Verifica si el servicio de ChatGPT está configurado y disponible."""
        return cls.get_client() is not None

    @classmethod
    def solve_with_chatgpt(cls, query_text: str) -> Optional[SolveResponse]:
        """
        Envía el problema o enunciado a ChatGPT para que lo comprenda y resuelva
        con formato estructurado y pedagógico.
        """
        client = cls.get_client()
        if not client:
            return None

        model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        start_time = time.time()

        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": cls.SYSTEM_PROMPT},
                    {"role": "user", "content": f"Resuelve el siguiente problema matemático paso a paso con formato de cuaderno:\n\n{query_text}"}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )

            raw_content = response.choices[0].message.content
            data = json.loads(raw_content)

            exec_time = round((time.time() - start_time) * 1000, 2)

            steps = []
            for s in data.get("steps", []):
                steps.append(StepDetail(
                    step_number=s.get("step_number", 1),
                    rule_name=s.get("rule_name", "Paso de Resolución"),
                    pattern=s.get("pattern"),
                    description=s.get("description", ""),
                    justification=s.get("justification"),
                    expression=s.get("expression", ""),
                    latex=s.get("latex", ""),
                    notebook_line=s.get("notebook_line")
                ))

            return SolveResponse(
                success=True,
                category=data.get("category", "general"),
                operation=data.get("operation", "reasoning"),
                pattern_detected=data.get("pattern_detected", "Resolución con ChatGPT AI"),
                input_expression=data.get("input_expression", query_text),
                input_latex=data.get("input_latex", query_text),
                result=data.get("result", ""),
                result_latex=data.get("result_latex", ""),
                steps=steps,
                notebook_format=data.get("notebook_format"),
                rule_applied=f"ChatGPT AI ({model_name}) - {data.get('rule_applied', 'Razonamiento Matemático')}",
                execution_time_ms=exec_time
            )

        except Exception as e:
            return None

    @classmethod
    def chat_tutor(cls, messages: List[Dict[str, str]]) -> str:
        """
        Permite una conversación interactiva con el tutor inteligente de matemáticas.
        """
        client = cls.get_client()
        if not client:
            return "El tutor ChatGPT no está configurado. Añade tu variable de entorno OPENAI_API_KEY en el archivo .env o en el servidor."

        model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

        system_msg = {
            "role": "system",
            "content": "Eres el Tutor Inteligente de Matemáticas de MathGloop. Respondes con amabilidad, pedagogía paso a paso, usando notación matemática limpia y ejemplos comprensibles en español."
        }

        all_msgs = [system_msg] + messages

        try:
            res = client.chat.completions.create(
                model=model_name,
                messages=all_msgs,
                temperature=0.4
            )
            return res.choices[0].message.content
        except Exception as e:
            return f"Error al comunicarse con ChatGPT: {str(e)}"
