"""Orquestación: turno de chat y checklist (dueño: B).
"""

import json

from context import seleccionar_contexto
from gemini_client import llamar_llm
from validators import clasificar, validar
from prompts import construir_prompt_chat, construir_prompt_checklist
from google.genai import errors
from config import MODEL
from state import guardar_turno, obtener_historial

MENSAJES_RECHAZO = {
    "sensitive": "No puedo dar datos personales ni el salario de otros empleados. Consúltalo en privado con tu manager.",
    "out_of_scope": "Este canal solo atiende el onboarding de empleados de Bridge SA.",
}


def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    return {"status": "ok", "mensaje": mensaje, "data": data or {}}


def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    return {"status": "error", "mensaje": mensaje, "data": {"errores": errores}}


def procesar_turno(state: dict, mensaje: str, model: str = MODEL) -> dict:
    """Procesa un turno de chat. Fail-closed: valida y clasifica antes de llamar al modelo."""
    errores = validar(mensaje)
    if errores:
        return respuesta_error("Input rechazado", errores)

    categoria = clasificar(mensaje)
    if categoria != "ok":
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": MENSAJES_RECHAZO.get(categoria, "No puedo responder a tu consulta."),
                "docs_usados": [],
                "metricas": None,
            },
        )

    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)

    prompt = construir_prompt_chat(empleado, dia, docs, faq, obtener_historial(state), mensaje)
    try:
        texto, metricas = llamar_llm(prompt, model=model)
    except errors.APIError as e:
        return respuesta_error("No se pudo responder", [f"Error de Gemini: {e.code}"])

    if not texto.strip():
        return respuesta_error("No se pudo responder", ["Gemini devolvió una respuesta vacía."])

    guardar_turno(state, mensaje, texto)
    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    )


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1-5)."""

    if type(dia) is not int or not 1 <= dia <= 5:
        return respuesta_error("Día de onboarding inválido", ["El día debe ser un entero del 1 al 5."])

    docs, _ = seleccionar_contexto("", empleado, dia)
    prompt = construir_prompt_checklist(empleado, dia, docs)

    try:
        texto, metricas = llamar_llm(prompt, json_mode=True)
        checklist = json.loads(texto)
    except errors.APIError as e:
        return respuesta_error("No se pudo generar el checklist", [f"Error de Gemini: {e.code}"])
    except json.JSONDecodeError:
        return respuesta_error("No se pudo generar el checklist", ["La respuesta no es un JSON válido."])

    fallos = validar_checklist(checklist, empleado["id"], dia, docs)

    if fallos:
        return respuesta_error("Hubo errores en la respuesta del LLM", fallos)

    return respuesta_ok(
        "Checklist generado",
        {"checklist": checklist, "docs_usados": [doc.get("id") for doc in docs], "metricas": metricas},
    )

def validar_checklist(checklist: dict, empleado_id: str, dia: int, docs: list[dict]) -> list[str]:
    if not isinstance(checklist, dict):
        return ["La respuesta no es un objeto JSON."]

    errores = []
    if checklist.get("empleado_id", "") != empleado_id:
        errores.append("El empleado_id no coincide con el pedido.")
    if type(checklist.get("dia")) is not int or checklist["dia"] != dia:
        errores.append("El día no coincide con el pedido.")
    resumen = checklist.get("mensaje_resumen")
    if not isinstance(resumen, str) or not resumen.strip():
        errores.append("El mensaje_resumen debe ser un texto no vacío.")

    tareas = checklist.get("tareas")
    if not isinstance(tareas, list) or not tareas:
        errores.append("El checklist no tiene tareas.")
        return errores

    ids_validos = [doc["id"] for doc in docs]
    for tarea in tareas:
        if not isinstance(tarea, dict):
            errores.append("Hay una tarea con formato incorrecto.")
            continue
        titulo = tarea.get("titulo")
        if not isinstance(titulo, str) or not titulo.strip():
            errores.append("El título de cada tarea debe ser un texto no vacío.")
        if tarea.get("fuente_doc") not in ids_validos:
            errores.append(f"Documento no válido: {tarea.get('fuente_doc')}")
        if tarea.get("completada") is not False:
            errores.append("Todas las tareas deben empezar sin completar.")
    return errores
