"""Estado de sesión e historial del chat."""

from config import MAX_HISTORY


def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    return {"empleado": empleado, "dia_onboarding": dia_onboarding, "messages": []}


def guardar_turno(estado: dict, mensaje: str, respuesta: str) -> None:
    historial = estado["messages"]
    historial.extend([
        {"role": "user", "text": mensaje},
        {"role": "assistant", "text": respuesta},
    ])
    del historial[:-MAX_HISTORY]


def obtener_historial(estado: dict) -> list[dict]:
    return [mensaje.copy() for mensaje in estado["messages"][-MAX_HISTORY:]]
