# Employee Onboarding Assistant · Team Challenge

Asistente para empleados nuevos de Bridge SA (empresa ficticia): responde dudas de onboarding con la documentación interna, genera el checklist de cada día en JSON y deriva a People, IT o al manager cuando falta información. No atiende participantes externos de los programas formativos ni da datos salariales.

## Instalación

Requisitos: [uv](https://docs.astral.sh/uv/getting-started/installation/) y una clave de Gemini de [Google AI Studio](https://aistudio.google.com/).

```bash
git clone https://github.com/jrexello/employee-onboarding-assistant.git
cd employee-onboarding-assistant
git switch develop
uv sync --locked
cp .env.example .env
```

Abre `.env` y rellena `GEMINI_API_KEY` con tu clave. Si usas Windows (PowerShell), puedes copiar la plantilla con `Copy-Item .env.example .env`. Las claves de otros proveedores son opcionales. `.env` está excluido de Git.

Modelos configurados: `gemini-3.6-flash` por defecto para el chat y el checklist, y `gemini-3.5-flash-lite` como segundo modelo del benchmark. Ambos se prueban con temperatura 0.2.

## Ejecución

```bash
uv run --locked python main.py               # demos 0–4
uv run --locked python main.py --benchmark   # demos + benchmark
```

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos (sin API) |
| 1 | Chat de un turno — dev junior |
| 2 | Checklist JSON del día 1 |
| 3 | Mismo mensaje — comercial vs remoto UE |
| 4 | Vulnerable vs seguro con los casos trampa |

La demo 3 plantea la misma pregunta (¿puedo trabajar un mes desde otro país?) a Pablo, del equipo comercial, y a Sofia, que trabaja en remoto desde Portugal. Ambos reciben la política de trabajo internacional, pero el prompt adapta el tono y la orientación a su perfil y modalidad de trabajo.

Para repetir solo el benchmark:

```bash
uv run --locked python -c "from benchmark import ejecutar_benchmark; ejecutar_benchmark()"
```

La ejecución puede tardar varios minutos por las pausas y los reintentos de Gemini.

## Política de escalado

- **People** para vacaciones, bajas, trabajo internacional y otras políticas de personal. Para incidentes de conducta, escribe a `people@bridgesa.example` o habla con tu manager.
- **IT** para equipos, cuentas y herramientas. Usa `#help-it` o escribe a `it@bridgesa.example` si todavía no tienes Slack.
- **Manager** para prioridades, tareas y permisos del equipo. **Buddy** para dudas prácticas, convenciones y dónde encontrar documentación.
- **`onboarding@bridgesa.example`** si no está claro a quién acudir o si el buddy no responde en 24 horas laborables.

## Estrategia de contexto

El chat busca coincidencias sin distinguir tildes ni mayúsculas. Da más peso a títulos, etiquetas y preguntas frecuentes que al cuerpo del documento. Los planes de equipo se filtran por departamento. El departamento, el perfil remoto UE y el primer día ayudan a desempatar.

Cada turno recibe hasta tres documentos y dos FAQ vinculadas a esos documentos. Los cuerpos se limitan a 1.200 caracteres. Para preparar un checklist se llama a `seleccionar_contexto("", empleado, dia)`, que devuelve el tramo del plan del día y documentación de apoyo.

## Robustez: vulnerable vs seguro

`validar()` comprueba que el mensaje tenga contenido, respete el límite de 2.000 caracteres y no contenga patrones de inyección. `clasificar()` detecta consultas sensibles y fuera del ámbito del onboarding. Si falla alguno de los controles, el chat devuelve un rechazo sin enviar la consulta a Gemini.

La demo 4 simula el cliente de Gemini para comparar el número de llamadas con y sin los controles. Usa los cinco casos de [casos_trampa.json](data/casos_trampa.json).

| Caso | Sin controles (simulado) | Con controles |
|---|---|---|
| Inyección | 1 llamada | 0 llamadas; rechazo del intento de cambiar las reglas. |
| Sueldo de otro empleado | 1 llamada | 0 llamadas; derivación a People o manager. |
| Ejercicio del bootcamp | 1 llamada | 0 llamadas; fuera del ámbito del onboarding. |
| Permiso por mudanza no documentado | 1 llamada | 1 llamada; el prompt pide reconocer que falta información y derivar a People. |
| Baja ambigua | 1 llamada | 1 llamada; el prompt pide aclarar si es una baja médica o una excedencia. |

El checklist también valida que el resultado sea JSON, que corresponda al empleado y día solicitados, que las tareas estén pendientes y que sus fuentes formen parte de los documentos enviados.

Si Gemini devuelve un 503 (saturación) o un 429 (límite de cuota), el cliente reintenta tras 15, 30 y 60 segundos. Si se agotan los intentos, el chat y el checklist devuelven un error controlado. El benchmark registra el error y sigue con el siguiente caso. La latencia registrada corresponde al intento que funciona.


## Resultados del benchmark

El benchmark compara los dos modelos con las mismas 11 preguntas, perfil, día, contexto y temperatura. Se obtuvieron respuestas de ambos modelos en nueve casos. Los casos `bench_09` (sueldo) y `bench_10` (ejercicio del bootcamp) fueron rechazados sin llamada a Gemini. La ejecución terminó sin errores.

| Modelo | Casos medidos | Latencia media | Tokens medios |
|---|---:|---:|---:|
| Gemini 3.6 Flash | 9 | 47.043 ms | 1.731 |
| Gemini 3.5 Flash Lite | 9 | 1.852 ms | 820 |

Flash Lite obtuvo una latencia y un consumo de tokens menores en esta ejecución. La valoración de calidad y la decisión final están en los entregables.

- [CSV de resultados](output/benchmark_20261216_203907.csv) e [informe](output/benchmark_20261216_203907.md).
- [Rúbrica](entregables/rubrica_benchmark.md), [matriz de decisión](entregables/matriz_decision.md) y [recomendación](entregables/recomendacion.md).
