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
