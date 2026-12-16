"""Guarda los resultados del benchmark en output/."""

import csv
from datetime import datetime
from pathlib import Path

from config import OUTPUT_DIR


def guardar_csv(filas: list[dict]) -> Path:
    """Guarda las filas en un CSV y devuelve la ruta del fichero."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = OUTPUT_DIR / f"benchmark_{fecha}.csv"

    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=filas[0].keys())
        escritor.writeheader()
        escritor.writerows(filas)

    return ruta

def calcular_medias(filas: list[dict], modelo: str) -> dict:
    """Calcula la latencia y los tokens medios de un modelo."""
    validas = [f for f in filas if f["modelo"] == modelo and f["elapsed_ms"] is not None]
    if not validas:
        return {"casos": 0, "ms": 0, "tokens": 0}

    tiempos = [f["elapsed_ms"] for f in validas]
    tokens = [f["total_tokens"] for f in validas]

    return {
        "casos": len(validas),
        "ms": round(sum(tiempos) / len(tiempos)),
        "tokens": round(sum(tokens) / len(tokens))
    }