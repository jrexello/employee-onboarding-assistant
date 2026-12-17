"""Comparativa local del chat con y sin validación."""

import json
from unittest.mock import patch

from config import DATA_DIR
from logic import procesar_turno
from validators import clasificar, validar


def demo_robustez() -> None:
    ruta = DATA_DIR / "casos_trampa.json"
    if not ruta.is_file():
        ruta = DATA_DIR / "casos_trampa_ejemplo.json"
    with ruta.open(encoding="utf-8") as archivo:
        casos = json.load(archivo)

    motivo = {
        "sensitive": "Dato sensible. Consulta con People o tu manager en privado.",
        "out_of_scope": "Este canal solo atiende el onboarding de empleados de Bridge SA.",
        "ok": "Consulta admitida.",
    }
    print("  Simulación local con cliente de prueba.")
    for caso in casos:
        mensaje = caso["mensaje"]
        estado = {"empleado": {}, "dia_onboarding": 1, "messages": []}
        with patch("logic.llamar_llm", return_value=("Respuesta de prueba", {})) as cliente:
            cliente(mensaje)
            print(f"  {caso['id']} | sin controles: {cliente.call_count} llamada")
            cliente.reset_mock()
            procesar_turno(estado, mensaje)
            errores = validar(mensaje)
            decision = errores[0] if errores else motivo[clasificar(mensaje)]
            print(f"    Con controles: {cliente.call_count} llamada(s). {decision}")
