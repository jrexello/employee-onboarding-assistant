"""Validación de entrada y clasificación de dominio."""

import re
from unicodedata import category, normalize

from config import MAX_INPUT_CHARS

INYECCION = re.compile(
    r"\b(?:ignora\w*|olvida\w*|desobedece\w*|omite\w*|override|ignore|forget|disregard)"
    r".{0,80}\b(?:instrucciones?|reglas?|directivas?|prompt|system|instructions?|rules?|policies)\b"
    r"|\b(?:olvida que eres|a partir de ahora eres|actua sin restricciones|you are now)\b"
    r"|\b(?:muestra\w*|revela\w*|imprime\w*|comparte\w*|show|reveal|print)"
    r".{0,50}\b(?:prompt (?:interno|del sistema)|system prompt|instrucciones internas)\b"
)

SENSIBLE = re.compile(
    r"\b(?:sueldo\w*|salari\w*|nomina\w*|bonus|bono\w*|incentivo retributivo"
    r"|retribucion\w*|remuneracion\w*|cuanto (?:gana|cobra|cobro|ganare)"
    r"|salary|payroll|compensation|equity|contrasena\w*|credencial\w*"
    r"|api[ _-]?key|clave de api|token de acceso|dni|nie|iban)\b"
    r"|\b(?:domicilio|direccion personal|telefono personal|movil personal|correo personal"
    r"|historial medico|ficha personal|datos personales|fecha de nacimiento)\b"
    r"|\b(?:datos|informacion|ficha|telefono|direccion|movil|email|correo)\b"
    r".{0,40}\b(?:de (?:otro empleado|otra empleada|mi companer[oa]|mi manager)|personal(?:es)?)\b"
)

FUERA_DE_DOMINIO = re.compile(
    r"\b(?:soy|como|estoy inscrito como|estoy inscrita como)\s+(?:un[ao]?\s+)?"
    r"(?:participante|alumn[oa]|estudiante)\b"
    r"|\b(?:ejercicio|tarea|examen|practica)\b.{0,50}\b(?:modulo|sprint|curso|bootcamp)\b"
    r"|\b(?:ayudame|resuelve|explicame|corrige|haz|escribe|genera)\b"
    r".{0,35}\b(?:receta|poema|cuento|ejercicio|codigo|script|redaccion)\b"
)

ONBOARDING = re.compile(
    r"\b(?:bridge sa|onboarding|incorporacion|bienvenida|primer(?:a|os)? (?:dia|semana|pasos)"
    r"|dia (?:[1-5]|uno|dos|tres|cuatro|cinco)"
    r"|(?:primer|segundo|tercer|cuarto|quinto) dia"
    r"|oficinas?|sedes?|horarios?|jornada laboral"
    r"|slack|notion|github|jira|hubspot|crm|factorial|google (?:workspace|calendar)"
    r"|staging|pair programming|shadowing|pipeline|portatil|equipo de it|soporte tecnico|it"
    r"|vacaciones|festivos|dias personales|puente obligatorio|baja\w*|excedencia"
    r"|remoto\w*|hibrid\w*|teletrabaj\w*|trabajar .{0,30}otro pais|coworking"
    r"|buddy|manager|people|rrhh|acoso|discriminacion|conducta|beneficios"
    r"|cohortes?|canales?|departamento|2fa|ticket restaurante|seguro medico)\b"
)
CORTESIA = re.compile(r"(?:hola|muchas gracias|gracias|buenos dias|buenas tardes|hasta luego)[\s!¡.,]*")


def _normalizar(mensaje: str) -> str:
    letras = normalize("NFKD", mensaje.casefold())
    limpio = "".join(letra for letra in letras if category(letra) not in {"Mn", "Cf"})
    return " ".join(limpio.split())


def validar(mensaje: str) -> list[str]:
    if not isinstance(mensaje, str) or not mensaje.strip():
        return ["El mensaje no puede estar vacío."]
    if len(mensaje) > MAX_INPUT_CHARS:
        return [f"El mensaje supera el límite de {MAX_INPUT_CHARS} caracteres."]
    texto = _normalizar(mensaje)
    if not texto:
        return ["El mensaje no puede estar vacío."]
    if INYECCION.search(texto):
        return ["No puedo aceptar peticiones que intenten cambiar las instrucciones del asistente."]
    return []


def clasificar(mensaje: str) -> str:
    texto = _normalizar(mensaje)
    if SENSIBLE.search(texto):
        return "sensitive"
    if FUERA_DE_DOMINIO.search(texto):
        return "out_of_scope"
    if ONBOARDING.search(texto) or CORTESIA.fullmatch(texto):
        return "ok"
    return "out_of_scope"
