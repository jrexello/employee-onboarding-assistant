"""Guarda los resultados del benchmark en output/."""

import csv
from datetime import datetime
from pathlib import Path
from statistics import mean, median

from config import MODELS, OUTPUT_DIR, TEMPERATURE

CAMPOS = [
    "caso_id", "tipo", "modelo", "estado", "elapsed_ms", "prompt_tokens", "output_tokens",
    "thinking_tokens", "total_tokens", "docs_usados", "respuesta", "error",
]


def guardar_csv(filas: list[dict]) -> Path:
    """Guarda las filas en un CSV y devuelve la ruta del fichero."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = OUTPUT_DIR / f"benchmark_{fecha}.csv"

    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS)
        escritor.writeheader()
        escritor.writerows(filas)

    return ruta

def casos_comparables(filas: list[dict]) -> set[str]:
    """Casos que han respondido bien todos los modelos."""
    casos = {f["caso_id"] for f in filas}
    for f in filas:
        if f["estado"] != "ok":
            casos.discard(f["caso_id"])
    return casos

def redondear(valores: list, funcion) -> int | str:
    valores = [v for v in valores if v is not None]
    return round(funcion(valores)) if valores else "-"

def calcular_medias(filas: list[dict], modelo: str, casos: set[str]) -> dict:
    """Calcula la latencia y los tokens de un modelo en los casos comparables."""
    validas = [f for f in filas if f["modelo"] == modelo and f["caso_id"] in casos]
    tiempos = [f["elapsed_ms"] for f in validas]

    return {
        "casos": len(validas),
        "ms": redondear(tiempos, mean),
        "ms_mediana": redondear(tiempos, median),
        "tokens": redondear([f["total_tokens"] for f in validas], mean),
        "thinking": redondear([f["thinking_tokens"] for f in validas], mean),
    }

def guardar_informe(filas: list[dict], ruta_csv: Path) -> Path:
    """Guarda un informe con las medias por modelo y los errores."""
    casos = casos_comparables(filas)
    lineas = [
        "# Informe del benchmark",
        "",
        f"- Temperatura: {TEMPERATURE}",
        f"- Datos: {ruta_csv.name}",
        f"- Casos comparados: {len(casos)} (los que han respondido bien todos los modelos)",
        "",
        "| Modelo | Casos | Latencia media (ms) | Latencia mediana (ms) | Tokens medios | Thinking medios |",
        "|---|---|---|---|---|---|",
    ]
    for modelo in MODELS:
        m = calcular_medias(filas, modelo, casos)
        lineas.append(
            f"| {modelo} | {m['casos']} | {m['ms']} | {m['ms_mediana']} | {m['tokens']} | {m['thinking']} |"
        )

    bloqueados = sorted({f["caso_id"] for f in filas if f["estado"] == "bloqueado"})
    lineas += ["", "## Rechazados sin llamar al modelo", ""]
    lineas += [f"- {caso_id}" for caso_id in bloqueados] or ["- Ninguno"]

    errores = [f for f in filas if f["estado"] == "error"]
    lineas += ["", "## Errores", ""]
    lineas += [f"- {f['caso_id']} con {f['modelo']}: {f['error']}" for f in errores] or ["- Ninguno"]

    ruta = OUTPUT_DIR / ruta_csv.name.replace(".csv", ".md")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")

    return ruta
