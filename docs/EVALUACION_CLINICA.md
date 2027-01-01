# Evaluación del motor clínico

Resultados con casos ficticios. **No son una validación clínica** y no predicen el desempeño con pacientes reales.

Para repetirla: `python tools/eval_clinical.py --verbose`

## Lenguaje cotidiano (`eval_lenguaje_real.json`, 140 casos)

| Medición | Diagnóstico esperado visible | Alerta correcta |
|---|---|---|
| Segundo grupo (40 casos), primera vez | 19 de 40 (48 %) | 27 de 40 (67 %) |
| Tercer grupo (40 casos), primera vez | 22 de 40 (55 %) | 29 de 40 (72 %) |
| Los 140 casos después de ajustar el motor con sus fallos | 98 % | 98 % |

La cifra honesta para frases nuevas es la del tercer grupo. La última está inflada porque el motor ya fue corregido con esas mismas frases.

Por eso la consulta muestra el motivo interpretado y permite cambiarlo en una lista: con el motivo correcto no se depende de que el texto se reconozca.

## Conjuntos por especialidad

Cirugía, ginecología, pediatría y radiología: 100 %. Medicina interna: 98 %. Conjunto general: 94 %, con alertas en 94 %.
Usan el mismo vocabulario del motor, así que sirven para detectar regresiones, no para medir precisión.

## Pendiente antes del uso con pacientes

- Revisión de todo el contenido por médicos de cada especialidad, con registro de quién y cuándo.
- Prueba con historias reales anonimizadas que nadie haya usado para ajustar el motor.
- Verificar el estado regulatorio como software de uso médico (INVIMA, Decreto 4725 de 2005).
- Confirmar si la Resolución 459 de 2012 (violencia sexual) ya fue reemplazada.

## Aprendizaje local

El programa aprende en cada equipo a reconocer cómo se escriben los motivos de consulta. Los modelos GGUF no se reentrenan.

- Aprende solo cuando el médico elige el motivo en la lista y firma el caso. Nunca aprende de su propia salida.
- Aplica lo aprendido con al menos 2 casos distintos del mismo módulo y mayoría a favor del mismo motivo.
- Solo agrega motivos. No quita los que reconoce el catálogo y no modifica alertas, escalas ni dosis.
- Se marca como aprendido en la consulta. En Ajustes se puede revisar, olvidar o desactivar.
- Queda cifrado en el equipo. No se envía ni se comparte entre instalaciones.

Falta medir con casos reales cuánto mejora y si induce errores.

## Preguntas libres («Pregúntele a Localmed»)

Busca en las cinco especialidades y en la biblioteca general, y el modelo local redacta solo con esos fragmentos.

- Las citas las asigna el programa comparando cada frase con las fuentes. Lo que no logra relacionar se marca con `[?]`.
- Las cifras con unidad que no estén en las fuentes generan un aviso. El aviso no detecta una dosis real aplicada a la indicación equivocada.
- El modelo solo redacta preguntas descriptivas (qué es, síntomas, causas, diagnóstico). En medicamentos, tratamiento, urgencias y conducta no redacta; se resalta la frase más relacionada: se muestra el texto literal. En pruebas, el modelo de 1.5B afirmó que losartán "se puede usar" en el embarazo y dio una dosis por toma como máxima diaria.
- Si ninguna fuente es pertinente, no responde.
- Sin modelo GGUF muestra los fragmentos encontrados.
- No guarda el texto de las preguntas.

Biblioteca general (`knowledge-base/sources/biblioteca`): MedlinePlus en español (dominio público), fichas de medicamentos de openFDA (CC0), guías con licencia CC BY y motivos del catálogo propio sin documento. Se regenera con `python tools/build_library.py`, también cuando cambie el catálogo. Las fichas son de Estados Unidos: presentaciones, indicaciones y registro pueden diferir de los de INVIMA. MedlinePlus es material para pacientes.

Medición: `python tools/eval_ask.py`. Son 24 preguntas cubiertas y 10 ajenas, usadas también para ajustar la búsqueda, así que la cifra es optimista. No es una validación clínica.

### Buscador y comparación de modelos (31 de diciembre de 2026)

La guía de dengue estaba instalada, pero quedaba quinta y solo se usan cuatro fragmentos. Ahora los mejores candidatos se
ordenan por su frase más parecida a la pregunta, se ignoran los fragmentos que solo tienen título y se consideran más
secciones de cada documento. `tools/eval_ask.py` comprueba además que la respuesta concreta esté en las fuentes: 24/24 temas,
8/8 respuestas y 10/10 preguntas ajenas rechazadas. El buscador se ajustó viendo esas preguntas, así que la cifra es optimista.

Con 16 preguntas, fuentes idénticas y una sola respuesta por modelo, Llama 3.2 3B respondió bien 6 y Qwen2.5 1.5B, 4. Llama
tardó 43 s frente a 19 s (mediana) y cometió errores más graves: inventó una indicación de insulina en bolo en cetoacidosis, con
cita y sin aviso automático. La calificación no la hizo un médico. Las citas indican parecido con la fuente, no que la frase sea correcta.

Después se añadieron sinónimos de lenguaje común y siete artículos CC BY (asma, ACV y seguridad de la dipirona). En preguntas
no vistas al medir: 26/36, luego 27/30 y 19/20. Son grupos distintos y pequeños; no prueban por sí solos una tendencia. Un acierto
significa que la fuente contiene un término esperado, no que un médico validó la respuesta. Faltan la dosis de dipirona, la ingestión
de pilas y el esquema de tuberculosis. Algunas preguntas ajenas (2 de 30) todavía muestran temas de salud no pertinentes.

Revisión médica: `python tools/build_review_list.py --llm` genera en `docs/revision/` un Excel con lo que responde Localmed, sus fuentes y los borradores pendientes.

## Urgencias en lenguaje común (2027-01-01)

Medido con tres grupos de frases escritas para esta prueba, sin validación médica:

- Las reglas solas detectaban 14 de 31 urgencias en el grupo 3, nunca visto. Con el detector por significado, 28 de 31, con 5 falsas alarmas en 22 consultas benignas.
- Los 3 fallos se corrigieron después con reglas fijas, así que el grupo 3 ya no sirve como examen: la próxima medición necesita frases nuevas, mejor de pacientes reales anonimizadas.
- El detector solo actúa si ninguna regla encontró una alerta y si está instalado el modelo de embeddings. Avisa «Posible urgencia: revise al paciente».
- Que no aparezca una alerta no descarta una urgencia.

Entrenar y medir: `python tools/train_urgency.py`. Solo medir: `python tools/train_urgency.py --check --final`.

## Chat directo con la IA («Consultar IA», 2027-01-01)

El modelo local siempre contesta y puede usar lo que sabe, también en tratamiento. Por eso el programa lo rodea de controles:

- En preguntas de conducta muestra, junto a la respuesta, la sección de pasos completa de la guía, sin pasar por el modelo.
- Marca con ⚠ las cifras con unidad que no están en las fuentes. No detecta una cifra real usada en el lugar equivocado.
- Si el mensaje describe a un paciente, las reglas clínicas muestran sus alertas sin depender del modelo.
- Avisa cuando ninguna fuente cubre la pregunta. La conversación no se guarda.

`python tools/eval_chat.py` hace 12 preguntas y busca palabras esperadas y errores peligrosos. Llama 3.2 3B pasó entre 9 y 10 según la corrida,
con instrucciones ajustadas viendo esas mismas preguntas: la cifra es optimista y no es una validación clínica. Las respuestas cambian
de una vez a otra. En pruebas omitió la aspirina en un posible infarto, ofreció glucosa oral a un paciente inconsciente y se negó a contestar;
se corrigió con guías nuevas y con los pasos literales, pero un modelo de 3B no tiene todo el conocimiento médico y seguirá cometiendo errores.

Guías nuevas en borrador: gasometría, asma o EPOC, primeros pasos en síndrome coronario e hipoglucemia con inconsciencia. Solo se pudo leer
completa la fuente de asma y EPOC; las demás se apoyan en resúmenes de búsqueda y omiten dosis y fórmulas no confirmadas. Revisarlas primero.

Con GPU dedicada, Llama escribe 32 palabras parciales por segundo frente a 6,7 en procesador (GTX 1650 Ti, i5-10300H). Si la GPU falla, se usa el procesador.

Detector de urgencias: con un cuarto grupo de frases nunca visto detectó 20 de 20 urgencias (las reglas solas, 12), con 3 falsas alarmas en 20
consultas benignas. Después se reentrenó con el grupo 3. El grupo 4 no se usa para entrenar.
