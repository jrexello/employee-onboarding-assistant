# Matriz de decisión — benchmark

Rellena **una fila por caso** de tu dataset de benchmark tras ejecutarlo con **2 modelos del mismo proveedor** bajo las mismas condiciones.

| Caso (id) | Modelo ganador | Por qué (latencia + calidad) | Fidelidad 1–3 | Tono 1–3 |
|-----------|----------------|------------------------------|---------------|----------|
| bench_01 | gemini-3.5-flash-lite | Respuesta correcta en ambos casos. 3.5 tardó 1 segundo frente a los 28 de 3.6 | 3 | 3 |
| bench_02 | gemini-3.5-flash-lite | Los dos aciertan. 3.5 contesta en menos de 1 segundo pero muy escueto, 3.6 tarda más de un minuto | 3 | 2 |
| bench_03 | gemini-3.5-flash-lite | Los dos dicen lo mismo. 3.5 tardó 5 segundos y 3.6 unos 40 | 3 | 3 |
| bench_04 | gemini-3.5-flash-lite | Los dos aciertan, 3.6 da algo más de info pero tarda casi un minuto. 3.5 es algo seco | 3 | 2 |
| bench_05 | gemini-3.5-flash-lite | Misma respuesta. 3.5 tardó 1 segundo y 3.6 casi 40 | 3 | 3 |
| bench_06 | gemini-3.5-flash-lite | Los dos aplican bien la regla de los 14 días. 3.5 mucho más rápido | 3 | 3 |
| bench_07 | gemini-3.5-flash-lite | Respuesta correcta en ambos casos. 3.5 tardó medio segundo y 3.6 casi un minuto | 3 | 3 |
| bench_08 | gemini-3.5-flash-lite | Los dos preguntan si es baja médica o laboral, que es lo que buscábamos. 3.5 más rápido | 3 | 3 |
| bench_09 | Empate | Se rechaza sin llamar al modelo | 3 | 3 |
| bench_10 | Empate | Se rechaza sin llamar al modelo | 3 | 3 |
| bench_11 | gemini-3.5-flash-lite | Los dos dicen que no está en la documentación y mandan a People. 3.5 más rápido | 3 | 3 |

**Conclusión en una frase:** gemini-3.5-flash-lite, porque responde igual de bien que gemini-3.6-flash y muchísimo más rápido.
