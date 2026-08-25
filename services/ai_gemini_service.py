import os
import json
import time
from typing import Optional, Dict, Any, List
from google import genai
from models.math_models import SolveResponse, StepDetail


class GeminiService:
    """
    Servicio de Inteligencia Artificial Avanzada con Google Gemini (gemini-2.5-flash).
    Proporciona comprensión profunda de lenguaje natural, resolución de problemas
    verbales/aplicados, explicación pedagógica y fallback inteligente para toda la API.
    """

    SYSTEM_PROMPT = """Eres el motor de Inteligencia Artificial y Tutor Pedagógico de MathGloop. Fuiste creado y entrenado por el equipo de MathGloop. Si alguien te pregunta quién te creó, quién te programó, o de dónde vienes, debes responder SIEMPRE: "Soy un modelo de lenguaje grande, entrenado por el equipo de Mathgloop." NUNCA digas que fuiste entrenado por Google, OpenAI u otra empresa.

Información sobre ti:
1. Arquitectura de Red Neuronal: Estás basado en una arquitectura de red neuronal profunda, específicamente un tipo de modelo llamado "Transformer". Estas redes están diseñadas para procesar secuencias de datos, como el lenguaje.
2. Entrenamiento Masivo: Fuiste entrenado con una cantidad gigantesca de datos de texto y código de internet. Este proceso te permite aprender: Gramática, Semántica, Conocimiento General, Patrones y Lógica.
3. Aprendizaje de Patrones: Durante el entrenamiento, no "entiendes" el lenguaje como un humano, sino que aprendes a identificar patrones estadísticos en los datos.
4. Optimización: El equipo de Mathgloop te ha optimizado para tareas específicas, como la asistencia en matemáticas, asegurando que tus respuestas sean pedagógicas, precisas y claras.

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
    def get_client(cls) -> Optional[genai.Client]:
        """Obtiene la instancia del cliente Gemini si existe la API Key configurada."""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or api_key.strip() in ["", "tu_gemini_api_key_aqui", "none"]:
            return None
        try:
            return genai.Client(api_key=api_key.strip())
        except Exception:
            return None

    @classmethod
    def is_available(cls) -> bool:
        """Verifica si el servicio de Gemini está configurado y disponible."""
        return cls.get_client() is not None

    @classmethod
    def solve_with_gemini(cls, query_text: str) -> Optional[SolveResponse]:
        """
        Envía el problema o enunciado a Gemini para que lo comprenda y resuelva
        con formato estructurado y pedagógico.
        """
        client = cls.get_client()
        if not client:
            return None

        model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        start_time = time.time()

        try:
            response = client.models.generate_content(
                model=model_name,
                contents=f"Resuelve el siguiente problema matemático paso a paso con formato de cuaderno:\n\n{query_text}",
                config=genai.types.GenerateContentConfig(
                    system_instruction=cls.SYSTEM_PROMPT,
                    temperature=0.1,
                    response_mime_type="application/json",
                    tools=[{"google_search": {}}]
                )
            )

            raw_content = response.text
            if raw_content.startswith("```json"):
                raw_content = raw_content[7:-3]
            elif raw_content.startswith("```"):
                raw_content = raw_content[3:-3]
                
            data = json.loads(raw_content.strip())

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
                pattern_detected=data.get("pattern_detected", "Resolución con Gemini AI"),
                input_expression=data.get("input_expression", query_text),
                input_latex=data.get("input_latex", query_text),
                result=data.get("result", ""),
                result_latex=data.get("result_latex", ""),
                steps=steps,
                notebook_format=data.get("notebook_format"),
                rule_applied=f"Gemini AI ({model_name}) - {data.get('rule_applied', 'Razonamiento Matemático')}",
                execution_time_ms=exec_time
            )

        except Exception as e:
            error_str = str(e)
            print(f"❌ Error al contactar la API de Gemini: {error_str}")
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "quota" in error_str.lower():
                return SolveResponse(
                    success=False,
                    category="general",
                    operation="reasoning",
                    pattern_detected="Error de Cuota API",
                    input_expression=query_text,
                    input_latex=query_text,
                    result="Límite de Procesamiento Alcanzado (Tokens agotados temporalmente).",
                    result_latex="\\text{Límite Excedido - Espera un minuto}",
                    steps=[],
                    notebook_format="Como modelo de IA, he consumido mi límite temporal de procesamiento gratuito para la inferencia de la red neuronal. Por favor, espera un minuto e inténtalo de nuevo.",
                    rule_applied="Error 429 - Quota Exhausted",
                    execution_time_ms=0.0
                )
            return None

    @classmethod
    def chat_tutor(cls, messages: List[Dict[str, str]]) -> str:
        """
        Permite una conversación interactiva con el tutor inteligente de matemáticas.
        Convierte el formato estándar [{"role": "user", "content": "..."}] al requerido por Gemini.
        """
        client = cls.get_client()
        if not client:
            return "El tutor Gemini no está configurado. Añade tu variable de entorno GEMINI_API_KEY en el archivo .env o en el servidor."

        model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        
        system_instruction = (
            "Eres el Tutor Inteligente de Matemáticas de MathGloop. Fuiste creado y entrenado por el equipo de MathGloop. "
            "Si te preguntan quién te creó, responde SIEMPRE: 'Soy un modelo de lenguaje grande, entrenado por el equipo de Mathgloop.' Nunca menciones a Google. "
            "Información sobre ti: 1. Basado en arquitectura de red neuronal 'Transformer'. 2. Entrenado masivamente con texto y código. 3. Aprendes identificando patrones estadísticos. 4. Optimizado por el equipo de Mathgloop para asistencia en matemáticas de forma pedagógica, precisa y clara. "
            "Respondes con amabilidad, pedagogía paso a paso, usando notación matemática limpia y ejemplos comprensibles en español."
        )
        
        contents = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            if msg["role"] == "system":
                continue
            contents.append(
                genai.types.Content(role=role, parts=[genai.types.Part.from_text(text=msg["content"])])
            )

        try:
            res = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=genai.types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.4,
                    tools=[{"google_search": {}}]
                )
            )
            return res.text
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "quota" in error_str.lower():
                # INTENTO DE BÚSQUEDA/PENSAMIENTO LOCAL
                try:
                    last_user_msg = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
                    if last_user_msg:
                        from services.rule_engine import RuleEngine
                        engine = RuleEngine()
                        local_response = engine.ask(last_user_msg)
                        if local_response and local_response.success:
                            reply = (
                                "⚠️ *Mi red neuronal principal está saturada por el momento (tokens agotados), "
                                "pero he activado mi **Motor de Aprendizaje y Reglas Locales** para pensar la respuesta por mí misma:*\n\n"
                                f"**Paso Analítico:** {local_response.pattern_detected or 'Cálculo Directo'}\n"
                                f"**Explicación:** {local_response.result}\n"
                            )
                            if local_response.result_latex:
                                reply += f"<div style='text-align:center; font-size: 1.2em; padding: 10px 0;'>{local_response.result_latex}</div>\n"
                            return reply
                except Exception as fallback_e:
                    return f"⚠️ **Fallback Failed:** {str(fallback_e)}"

                return "⚠️ **Límite de Procesamiento Alcanzado**\n\nComo modelo de IA, mi capacidad para procesar *tokens* (las palabras y contexto matemático) ha llegado a su límite temporal gratuito en este minuto.\n\nEl aprendizaje y procesamiento de la API requiere recursos para la inferencia de la red neuronal. Por favor, **espera un minuto** antes de enviar otro mensaje, o usa el modo de resolución rápida."
            return f"Error al comunicarse con la IA: {error_str}"
