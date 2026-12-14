"""Carga y selección de documentación de onboarding."""

import json
import re
from unicodedata import combining, normalize

from config import DATA_DIR, MAX_DOCS, MAX_FAQ

DEPARTAMENTOS = {"engineering", "sales", "operations"}
PALABRAS_COMUNES = {
    "como", "con", "cual", "cuales", "cuando", "cuantos", "debo", "del",
    "desde", "dia", "dias", "donde", "esta", "este", "hace", "hago", "hay",
    "hoy", "las", "los", "me", "otro", "para", "por", "puedo", "que",
    "quien", "se", "sin", "soy", "tengo", "un", "una", "uno",
}
MAX_CUERPO = 1200


def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as archivo:
        return json.load(archivo)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for empleado in _cargar("empleados_demo.json"):
        if empleado["id"] == empleado_id:
            return empleado
    raise ValueError(f"Empleado no encontrado: {empleado_id}")


def _palabras(texto: str) -> set[str]:
    normalizado = normalize("NFKD", texto.casefold())
    sin_tildes = "".join(letra for letra in normalizado if not combining(letra))
    return set(re.findall(r"[a-z0-9]{2,}", sin_tildes)) - PALABRAS_COMUNES


def _preparar_doc(doc: dict, dia: int, checklist: bool) -> dict:
    cuerpo = doc["cuerpo"]
    if checklist:
        secciones = re.split(r"(?=Día [1-5]:)", cuerpo)
        cuerpo = next((texto for texto in secciones if texto.startswith(f"Día {dia}:")), cuerpo)
    if len(cuerpo) > MAX_CUERPO:
        cuerpo = cuerpo[:MAX_CUERPO - 1].rsplit(" ", 1)[0] + "…"
    return {**doc, "cuerpo": cuerpo.strip()}


def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Usa una consulta vacía para seleccionar las fuentes del checklist diario."""
    departamento = empleado.get("departamento")
    docs = [
        doc for doc in cargar_docs()
        if doc["departamento"] not in DEPARTAMENTOS or doc["departamento"] == departamento
    ]
    if not consulta.strip():
        ids = ["doc_bienvenida_01", "doc_it_02"] if dia == 1 else ["doc_people_01"]
        if dia == 1 and departamento == "engineering":
            ids[1] = "doc_it_03"
        diarios = [doc for doc in docs if doc["departamento"] == departamento]
        diarios += [doc for doc_id in ids for doc in docs if doc["id"] == doc_id]
        return [_preparar_doc(doc, dia, checklist=True) for doc in diarios[:MAX_DOCS]], []

    palabras = _palabras(consulta)
    ids = {doc["id"] for doc in docs}
    faqs = []
    puntos_faq = {}
    for faq in cargar_faq():
        if faq["doc_id"] not in ids:
            continue
        etiquetas = _palabras(" ".join(faq["tags"]))
        puntos = 3 * len(palabras & etiquetas) + len(palabras & _palabras(faq["pregunta"]))
        if puntos:
            faqs.append((puntos, faq))
            doc_id = faq["doc_id"]
            puntos_faq[doc_id] = max(puntos, puntos_faq.get(doc_id, 0))

    relevancia = []
    for doc in docs:
        titulo_y_tags = " ".join([doc["titulo"], *doc["tags"]])
        puntos = (
            3 * len(palabras & _palabras(titulo_y_tags))
            + len(palabras & _palabras(doc["cuerpo"]))
            + puntos_faq.get(doc["id"], 0)
        )
        if puntos:
            prioridad = 2 * (doc["departamento"] == departamento)
            if dia == 1 and "primer_dia" in doc["tags"]:
                prioridad += 1
            if empleado.get("perfil") == "remoto_eu" and doc["id"] == "doc_rrhh_02":
                prioridad += 1
            relevancia.append(((puntos, prioridad), doc))

    relevancia.sort(key=lambda item: item[0], reverse=True)
    if relevancia and relevancia[0][0][0] >= 3:
        relevancia = [item for item in relevancia if item[0][0] >= 2]
    seleccion = [_preparar_doc(doc, dia, checklist=False) for _, doc in relevancia[:MAX_DOCS]]
    ids_seleccionados = {doc["id"] for doc in seleccion}
    faqs.sort(key=lambda item: item[0], reverse=True)
    return seleccion, [faq for _, faq in faqs if faq["doc_id"] in ids_seleccionados][:MAX_FAQ]
