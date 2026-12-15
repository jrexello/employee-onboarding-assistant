"""Construcción de prompts del asistente (dueño: B). Solo devuelve texto."""

from config import MAX_HISTORY

PLANTILLA_CHAT = """Eres el asistente de onboarding de Bridge SA.
Responde solo con la información de <docs> y <faq>. Si no está, dilo y deriva al contacto que indiquen los documentos o, si no indican ninguno, según el tema:
- Vacaciones, bajas, trabajo internacional y políticas de personal: People (people@bridgesa.example).
- Equipos, cuentas y herramientas: IT (#help-it en Slack o it@bridgesa.example).
- Prioridades, tareas y permisos del equipo: su manager.
- Dudas prácticas, convenciones y dónde encontrar documentación: su buddy.
- Si no está claro a quién acudir: onboarding@bridgesa.example.
No inventes políticas, plazos ni cifras.
Si la pregunta admite varias interpretaciones, explica cada caso por separado, sin mezclar sus pasos, y pregunta cuál es el suyo.
Tono: {tono}

<empleado>
{empleado}
</empleado>

<docs>
{docs}
</docs>

<faq>
{faq}
</faq>

<historial>
{historial}
</historial>

<pregunta>
{pregunta}
</pregunta>
"""

TONOS_POR_DIA = {
    1: "bienvenida cercana; prioriza accesos y primeros pasos.",
    3: "directo, sin repetir la bienvenida; prioriza conocer al equipo, sus procesos y las primeras tareas.",
}


def bloque_empleado(empleado: dict, dia: int) -> str:
    return (
        f"Nombre: {empleado.get('nombre', 'Desconocido')}\n"
        f"Rol: {empleado.get('rol', 'Desconocido')}\n"
        f"Departamento: {empleado.get('departamento', 'Desconocido')}\n"
        f"Perfil: {empleado.get('perfil', 'Desconocido')}\n"
        f"Modalidad: {empleado.get('modalidad', 'Desconocido')}\n"
        f"Ubicación: {empleado.get('ubicacion', 'Desconocido')}\n"
        f"Manager: {empleado.get('manager', 'Desconocido')}\n"
        f"Día de onboarding: {dia}"
    )


def bloque_docs(docs: list[dict]) -> str:
    lineas = []
    for doc in docs:
        doc_id = doc["id"]
        titulo = doc["titulo"]
        cuerpo = doc["cuerpo"]
        lineas.append(f"[{doc_id}] Título: {titulo}\nContenido: {cuerpo}")
    return "\n\n".join(lineas)


def bloque_faq(faqs: list[dict]) -> str:
    lineas = []
    for faq in faqs:
        faq_id = faq["id"]
        pregunta = faq["pregunta"]
        respuesta_corta = faq["respuesta_corta"]
        doc_id = faq["doc_id"]
        lineas.append(
            f"[{faq_id}] (fuente: {doc_id})\n"
            f"P: {pregunta}\n"
            f"R: {respuesta_corta}"
        )
    return "\n\n".join(lineas)


def bloque_historial(messages: list[dict]) -> str:
    if not messages:
        return "(sin mensajes previos)"
    lineas = []
    for mensaje in messages[-MAX_HISTORY:]:   # los últimos MAX_HISTORY
        rol = mensaje["role"]
        texto = mensaje["text"]
        lineas.append(f"{rol}: {texto}")
    return "\n".join(lineas)


def construir_prompt_chat(empleado: dict, dia: int, docs: list[dict],
                          faq: list[dict], messages: list[dict], pregunta: str) -> str:
    return PLANTILLA_CHAT.format(
        tono=TONOS_POR_DIA.get(dia, "profesional y claro; responde solo con la información de los documentos."),
        empleado=bloque_empleado(empleado, dia),
        docs=bloque_docs(docs),
        faq=bloque_faq(faq),
        historial=bloque_historial(messages),
        pregunta=pregunta,
    )