# Recomendación — Employee Onboarding Assistant

## Caso de uso

Nuestro asistente ayuda a los empleados nuevos de Bridge SA en sus primeros días. Responde dudas usando la documentación interna, prepara el checklist de cada día en JSON y dice a quién acudir cuando algo no está en los documentos. No da sueldos ni datos de otros empleados, no atiende a alumnos de los programas formativos y no se inventa políticas.

## ¿Por qué un LLM de texto y no otra familia de modelo?

Las preguntas llegan en lenguaje natural y cada una es distinta, así que hace falta un modelo que las entienda y conteste con sus propias palabras, o en JSON. No tenemos datos etiquetados para entrenar un clasificador, y los documentos pueden cambiar sin tener que reentrenar nada. Un modelo que solo busca documentos parecidos a la pregunta nos daría el documento, pero no la respuesta redactada. Y tampoco hay imágenes ni voz. Los rechazos (sueldos, temas fuera del onboarding, inyecciones) se hacen sin modelo, con reglas en `validators.py`.

## Modelo recomendado para producción

`gemini-3.5-flash-lite` para el chat en tiempo real.

## Modelo alternativo (opcional)

Para el checklist se podría usar `gemini-3.6-flash`, porque se genera una vez al día y ahí no importa tanto que tarde. Pero no lo hemos medido en el benchmark (solo probamos el chat), así que antes habría que comparar los dos modelos también con el checklist.

## Trade-off principal

Con flash-lite ganamos mucha velocidad (menos de 1 segundo en la mayoría de preguntas, frente a unos 45 de 3.6) y gastamos la mitad de tokens. Lo que perdemos es que a veces contesta muy escueto y explica menos. En fidelidad no hemos visto diferencia: los dos usan solo lo que dicen los documentos.

## ¿Qué pasaría si duplicáramos el tráfico?

Si duplicamos las preguntas, duplicamos los tokens: cada pregunta gasta unos 800 tokens con flash-lite y unos 1.700 con 3.6. Con 3.6 se notaría antes, porque gasta el doble por pregunta y en el benchmark ya nos dio errores 429 (cuota) y 503 (saturación). Con flash-lite el gasto también sube, pero cada pregunta es más barata y rápida. Los rechazos no gastan tokens, porque se hacen antes de llamar al modelo.

## Riesgo o condición

No usaríamos flash-lite si las preguntas fueran más complicadas y necesitaran razonar más, porque ahí sus respuestas cortas se podrían quedar cojas. Antes de desplegar probaríamos con más preguntas reales, no solo 11, y revisaríamos que el checklist JSON también sale bien con este modelo.

## Bonus (opcional) · Resumen del historial

No lo hemos implementado: ahora al prompt solo le pasamos los 4 últimos turnos y los anteriores no se usan. Resumir los turnos antiguos con el LLM permitiría recordar más conversación con pocos tokens, pero cuesta una llamada extra, se pueden perder detalles y el resumen podría guardar datos sensibles.
