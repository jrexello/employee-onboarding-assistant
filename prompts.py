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

TONOS_POR_PERFIL = {
    "dev_junior": "amigable e informativo. Prioriza explicaciones sencillas y ejemplos prácticos.",
    "comercial": "profesional y cercano. Evita tecnicismos y prioriza las herramientas comerciales.",
    "remoto_eu": "amigable pero profesional. Evita expresiones populares españolas y prioriza las políticas de trabajo remoto e internacional."
}

TONOS_POR_DIA = {
    1: "bienvenida cercana; prioriza accesos y primeros pasos.",
    3: "directo, sin repetir la bienvenida; prioriza conocer al equipo, sus procesos y las primeras tareas.",
}

TONO_DEFECTO = "profesional y claro; responde solo con la información de los documentos."

PLANTILLA_CHECKLIST = """
Eres el encargado de onboarding de una empresa.
Responde únicamente con un JSON que tenga esta estructura:

{{
    empleado_id: str,
    dia: int,
    tareas: [
        {{
            titulo: str,
            fuente_doc: str,
            completada: bool
        }}
    ],
    mensaje_resumen: str
}}

Donde los campos son:
empleado_id: Identificador del empleado, que es {empleado_id} 
dia: Día de onboarding simulado (1 - 5) 
tareas: Lista de acciones para ese día 
tareas[].titulo: Qué debe hacer el empleado, en lenguaje claro 
tareas[].fuente_doc: Id del documento de `onboarding_docs.json` que justifica la tarea 
tareas[].completada: false al generar el plan (el empleado aún no la ha hecho) 
mensaje_resumen: Frase corta de orientación para ese día

Prepara el plan del día {dia} de onboarding de este empleado usando solo la información de <docs>
No inventes tareas, políticas ni plazos.
Tono: {tono}

<empleado>
{empleado}
</empleado>

<docs>
{docs}
</docs>
"""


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


def elegir_tono(dia: int, perfil: str) -> str:
    """Elige un tono apropiado segun la situacion"""
    tonos = [TONOS_POR_DIA.get(dia, TONO_DEFECTO)]
    if perfil in TONOS_POR_PERFIL:
        tonos.append(TONOS_POR_PERFIL[perfil])

    return "\n".join(tonos)


def construir_prompt_chat(empleado: dict, dia: int, docs: list[dict],
                          faq: list[dict], messages: list[dict], pregunta: str) -> str:
    return PLANTILLA_CHAT.format(
        tono=elegir_tono(dia, empleado.get("perfil", "")),
        empleado=bloque_empleado(empleado, dia),
        docs=bloque_docs(docs),
        faq=bloque_faq(faq),
        historial=bloque_historial(messages),
        pregunta=pregunta,
    )

def construir_prompt_checklist(empleado: dict, dia: int, docs: list[dict]) -> str:
    return PLANTILLA_CHECKLIST.format(
        tono = elegir_tono(dia, empleado.get("perfil", "")),
        dia = dia,
        empleado = bloque_empleado(empleado, dia),
        empleado_id = empleado.get("id", "Desconocido"),
        docs = bloque_docs(docs)
    )