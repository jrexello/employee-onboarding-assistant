"""Cliente del LLM: llama a Gemini y devuelve texto y métricas."""

import os
import time
from google import genai
from google.genai import types
from google.genai import errors
from dotenv import load_dotenv

from config import MODEL, TEMPERATURE

load_dotenv()

def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Llama al modelo y devuelve (texto, metricas).

    metricas: {"elapsed_ms", "prompt_tokens", "output_tokens", "total_tokens"}.
    Con json_mode=True el texto debe ser un JSON válido.
    """

    gemini_api_key = os.environ.get("GEMINI_API_KEY")
    if not gemini_api_key:
        raise ValueError("API Key de Gemini no encontrada")

    client = genai.Client(api_key=gemini_api_key)
    config = types.GenerateContentConfig(
        temperature=temperature,
        response_mime_type="application/json" if json_mode else "text/plain"
    )

    inicio = time.perf_counter()
    try:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=config
        )
    except errors.APIError as e:
        print(f"Error al llamar a la API de Gemini: {e}")
        response = None
    finally:
        elapsed_ms = (time.perf_counter() - inicio) * 1000

    if response is None:
        return "", {
            "elapsed_ms": round(elapsed_ms),
            "prompt_tokens": None,
            "output_tokens": None,
            "total_tokens": None,
        }

    uso = response.usage_metadata
    metricas = {
        "elapsed_ms": round(elapsed_ms),
        "prompt_tokens": uso.prompt_token_count if uso else None,
        "output_tokens": uso.candidates_token_count if uso else None,
        "total_tokens": uso.total_token_count if uso else None,
    }

    return response.text or "", metricas
