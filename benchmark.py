"""Benchmark: cada caso x cada modelo (dueño: D)."""

import json
import time

from config import DATA_DIR, PAUSA_BENCHMARK, MODELS
from state import inicializar_estado
from logic import procesar_turno
from context import buscar_empleado
from report import guardar_csv, guardar_informe

def cargar_preguntas() -> list[dict]:
    """Lee los casos de data/preguntas_benchmark.json."""

    with open(DATA_DIR / "preguntas_benchmark.json", encoding="utf-8") as f:
        preguntas = json.load(f)

    if not isinstance(preguntas, list):
        raise RuntimeError("El formato de las preguntas del benchmark es incorrecto")
    
    return preguntas

def ejecutar_caso(caso: dict, modelo: str) -> dict:
    """Ejecuta un caso con un modelo y devuelve una fila de resultados."""
    empleado = buscar_empleado(caso["empleado_id"])
    state = inicializar_estado(empleado, caso["dia"])
    fila = {"caso_id": caso["id"], "tipo": caso["tipo"], "modelo": modelo}

    try:
        resultado = procesar_turno(state, caso["prompt"], modelo)
    except Exception as e:
        return {**fila, "estado": "error", "error": f"{type(e).__name__}: {e}"}

    data = resultado["data"]
    metricas = data.get("metricas") or {}
    if resultado["status"] == "error":
        estado = "error"
    elif data.get("metricas") is None:
        estado = "bloqueado"
    else:
        estado = "ok"

    total = metricas.get("total_tokens")
    prompt = metricas.get("prompt_tokens")
    salida = metricas.get("output_tokens")
    thinking = total - prompt - salida if None not in (total, prompt, salida) else None

    return {
        **fila,
        "estado": estado,
        "elapsed_ms": metricas.get("elapsed_ms"),
        "prompt_tokens": prompt,
        "output_tokens": salida,
        "thinking_tokens": thinking,
        "total_tokens": total,
        "docs_usados": ", ".join(data.get("docs_usados", [])),
        "respuesta": data.get("respuesta", ""),
        "error": "; ".join(data.get("errores", [])),
    }

def ejecutar_benchmark() -> list[dict]:
    """Ejecuta data/preguntas_benchmark.json con cada modelo de MODELS."""
    filas = []
    for caso in cargar_preguntas():
        for m in MODELS:
            fila = ejecutar_caso(caso, m)
            filas.append(fila)
            print(f"  {fila['caso_id']} con {m}: {fila['error'] or fila['estado']}")
            if fila["estado"] != "bloqueado":
                time.sleep(PAUSA_BENCHMARK)

    ruta = guardar_csv(filas)
    print(f"  CSV guardado en {ruta}")
    ruta_informe = guardar_informe(filas, ruta)
    print(f"  Informe guardado en {ruta_informe}")
    return filas
