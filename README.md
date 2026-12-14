# Employee Onboarding Assistant · Team Challenge

Asistente para empleados nuevos de Bridge SA (empresa ficticia): responde dudas de onboarding con la documentación interna, genera el checklist de cada día en JSON y deriva a People, IT o al manager cuando falta información. No atiende participantes externos de los programas formativos ni da datos salariales.

## Instalación

```bash
git clone https://github.com/jrexello/employee-onboarding-assistant.git
cd employee-onboarding-assistant
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
touch .env                       # añade GEMINI_API_KEY con tu clave
```

> **Alternativa con `uv`:** `uv venv --python 3.12` en lugar de `python -m venv .venv` y `uv pip install -r requirements.txt` en lugar de `pip install -r requirements.txt` (ver el taller de entornos virtuales).

## Claves necesarias

| Variable | Dónde se obtiene | ¿Obligatoria? |
|---|---|---|
| `GEMINI_API_KEY` | aistudio.google.com → Get API key | Sí |
| `COHERE_API_KEY` | dashboard.cohere.com → API keys | Solo para el estudio entre proveedores |
| `HF_TOKEN` | huggingface.co → Settings → Access Tokens | Solo para el estudio entre proveedores |

Modelos usados: `<modelo del chat>` y `<modelo alternativo>` (temperatura `<0.2>`).

## Ejecución

```bash
python main.py               # demos 0–4
python main.py --benchmark   # + benchmark (Parte 4): CSV e informe en output/
```

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos (sin API) |
| 1 | Chat de un turno — dev junior |
| 2 | Checklist JSON del día 1 |
| 3 | Mismo mensaje — comercial vs remoto UE |
| 4 | Vulnerable vs seguro con los casos trampa |

## Política de escalado

- **People** para vacaciones, bajas, trabajo internacional y otras políticas de personal. Para incidentes de conducta, escribe a `people@bridgesa.example` o habla con tu manager.
- **IT** para equipos, cuentas y herramientas. Usa `#help-it` o escribe a `it@bridgesa.example` si todavía no tienes Slack.
- **Manager** para prioridades, tareas y permisos del equipo. **Buddy** para dudas prácticas, convenciones y dónde encontrar documentación.
- **`onboarding@bridgesa.example`** si no está claro a quién acudir o si el buddy no responde en 24 horas laborables.

## Estrategia de contexto

El chat busca coincidencias sin distinguir tildes ni mayúsculas. Da más peso a títulos, etiquetas y preguntas frecuentes que al cuerpo del documento. Los planes de equipo se filtran por departamento. El departamento, el perfil remoto UE y el primer día ayudan a desempatar.

Cada turno recibe hasta tres documentos y dos FAQ vinculadas a esos documentos. Los cuerpos se limitan a 1.200 caracteres. Para preparar un checklist se llama a `seleccionar_contexto("", empleado, dia)`, que devuelve el tramo del plan del día y documentación de apoyo.

## Robustez: vulnerable vs seguro

<Qué valida `validar()`, cómo decide `clasificar()` y qué pasa con cada uno de vuestros 5 casos trampa en modo vulnerable y en modo seguro.>

## Resultados del benchmark

<Modelos comparados, latencia y tokens medios (ver `output/`), modelo elegido y por qué. Enlace a `entregables/matriz_decision.md` y `entregables/recomendacion.md`.>
