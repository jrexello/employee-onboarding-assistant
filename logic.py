"""Orquestación: turno de chat y checklist (dueño: B).
"""

from context import seleccionar_contexto
from gemini_client import llamar_llm
from validators import clasificar, validar
from prompts import construir_prompt_chat

MENSAJES_RECHAZO = {
    "sensitive": "No puedo dar datos personales ni el salario de otros empleados. Consúltalo en privado con tu manager.",
    "out_of_scope": "Este canal solo atiende el onboarding de empleados de Bridge SA.",
}


def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    return {"status": "ok", "mensaje": mensaje, "data": data or {}}


def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    return {"status": "error", "mensaje": mensaje, "data": {"errores": errores}}


def procesar_turno(state: dict, mensaje: str) -> dict:
    """Procesa un turno de chat. Fail-closed: valida y clasifica antes de llamar al modelo.

    TODO (B, D3): prompt con <empleado>, <docs>, <historial> y <pregunta>,
    tono según el perfil y día de onboarding; historial acotado a 4 turnos.
    """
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

    prompt = construir_prompt_chat(empleado, dia, docs, faq, state["messages"], mensaje)
    texto, metricas = llamar_llm(prompt)

    state["messages"].append({"role": "user", "text": mensaje})
    state["messages"].append({"role": "assistant", "text": texto})
    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    )


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera el checklist JSON del día de onboarding (1–5).

    TODO (B, D4): pedir el JSON al modelo (json_mode=True), parsearlo y validarlo.
    STUB: checklist fijo con el formato del enunciado.
    """
    checklist = {
        "empleado_id": empleado.get("id"),
        "dia": dia,
        "tareas": [
            {
                "id": "t01",
                "titulo": "[stub] Unirse a los canales obligatorios de Slack",
                "completada": False,
                "fuente_doc": "doc_it_02",
            }
        ],
        "mensaje_resumen": "[stub] Checklist de prueba",
    }
    return respuesta_ok(
        "Checklist generado (stub)",
        {"checklist": checklist, "docs_usados": ["doc_it_02"], "metricas": None},
    )

def validar_checklist(checklist: dict, empleado_id: str, dia: int, docs: list[dict]) -> list[str]:
    if not isinstance(checklist, dict):
        return ["La respuesta no es un objeto JSON."]

    errores = []
    if checklist.get("empleado_id", "") != empleado_id:
        errores.append("El empleado_id no coincide con el pedido.")
    if checklist.get("dia", "") != dia:
        errores.append("El día no coincide con el pedido.")
    if not checklist.get("mensaje_resumen"):
        errores.append("Falta el mensaje_resumen.")

    tareas = checklist.get("tareas")
    if not isinstance(tareas, list) or not tareas:
        errores.append("El checklist no tiene tareas.")
        return errores

    ids_validos = [doc["id"] for doc in docs]
    for tarea in tareas:
        if not isinstance(tarea, dict):
            errores.append("Hay una tarea con formato incorrecto.")
            continue
        if not tarea.get("titulo"):
            errores.append("Hay una tarea sin título.")
        if tarea.get("fuente_doc") not in ids_validos:
            errores.append(f"Documento no válido: {tarea.get('fuente_doc')}")
        if tarea.get("completada") is not False:
            errores.append("Todas las tareas deben empezar sin completar.")
    return errores
