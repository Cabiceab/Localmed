# Videos de comercialización: cómo se usa cada módulo

Guion para grabar demos claras, en español, pensadas para vender Localmed a consultorios con recursos distintos. Cada video muestra **qué hacer con lo que hay**, no un hospital ideal.

Localmed no sustituye el criterio médico. En pantalla debe verse siempre: *borrador para revisión médica*.

## Los cuatro niveles de uso

Estos niveles describen **recursos clínicos disponibles**, no la potencia del computador. El mismo módulo sirve en los cuatro; cambia la recomendación.

| Nivel | Dónde ocurre | Qué suele faltar | Qué debe mostrar el video |
| :--- | :--- | :--- | :--- |
| 1. Primer nivel | Puesto de salud o consultorio rural | Laboratorio, imágenes, especialista | Signos vitales, banderas rojas, conducta inmediata y **cuándo remitir** |
| 2. Consultorio con apoyo básico | Medicina general con laboratorio limitado | TC, UCI, algunas pruebas | Qué pedir primero, qué se puede diferir, plan de seguimiento |
| 3. Hospital local | Urgencias con RX y laboratorio | Algunas subespecialidades | Integrar labs e imágenes, escalas, comunicación de hallazgos urgentes |
| 4. Alta complejidad | Institución con todos los módulos | Casi nada | Flujo completo: consulta, RAG, informe, firma, exportación y, si aplica, visor DICOM |

En paralelo, el video de instalación muestra el modelo Localmed según el equipo:

- 4 GB: **Localmed Ligero**
- ~8 GB (portátil típico): **Localmed Consultorio** · Built with Llama
- 16 GB: **Localmed Estándar**
- 32 GB: **Localmed Pro**

No mostrar **Localmed Evaluación 3B** en material comercial.

## Piezas a grabar

Duración sugerida: 90–150 segundos por clip. Un clip = un módulo + un nivel. Hay 5 módulos × 4 niveles = 20 clips cortos, más 3 clips transversales.

### Transversales

1. **Arranque offline** — activar licencia, abrir Modelos locales, ver hardware, instalar el modelo recomendado y Localmed Índice.
2. **Modo demostración** — trabajar sin GGUF: reglas, escalas y RAG léxico. Útil en nivel 1 mientras llega el modelo.
3. **Cierre médico** — revisar el borrador, firmar, exportar PDF y dejar claro que la IA no firma sola.

### Medicina Interna

Caso tipo: adulto con dolor torácico o disnea.

- **Nivel 1:** solo edad, motivo, PA, FC, FR, SpO2, Glasgow. El video enseña a completar signos vitales aunque no haya ECG ni troponina. Localmed marca banderas, pide datos faltantes y sugiere traslado si hay inestabilidad.
- **Nivel 2:** se añaden glucometría y un laboratorio básico. El video muestra escalas y el plan “pedir / no pedir todavía”.
- **Nivel 3:** ECG y RX de tórax descritos en texto. Se ve el diferencial ordenado y las citas de la base local.
- **Nivel 4:** caso completo, análisis con modelo local, edición del plan, firma y exportación.

### Cirugía General

Caso tipo: dolor abdominal / abdomen agudo, fases pre, intra y postoperatoria.

- **Nivel 1:** signos de irritación peritoneal, constantes y decisión de remitir. Sin laboratorio.
- **Nivel 2:** hemograma y parcial de orina si existen; si no, el sistema declara la información faltante.
- **Nivel 3:** fase preoperatoria con imágenes descritas; checklist y banderas.
- **Nivel 4:** recorrido de las tres fases, preparación, consideraciones intraoperatorias y seguimiento postoperatorio.

### Pediatría

Caso tipo: lactante febril o dificultad respiratoria. El peso es obligatorio.

- **Nivel 1:** edad en meses/días, peso, SpO2, llenado capilar. Sin báscula no se habla de dosis. El video insiste en ese bloqueo.
- **Nivel 2:** vacunación PAI y signos vitales por edad.
- **Nivel 3:** laboratorios y signos de alarma para el cuidador.
- **Nivel 4:** consulta completa, orientación ponderal referenciada, firma y nota para la familia.

### Ginecología y Obstetricia

Caso tipo: gestante con cefalea e hipertensión, o puérpera con sangrado.

- **Nivel 1:** estado gestacional, PA, signos de alarma y remisión. Prueba de embarazo “no realizada” se declara, no se inventa.
- **Nivel 2:** FUM, edad gestacional, fórmula obstétrica y control prenatal básico.
- **Nivel 3:** escalas (preeclampsia, MEOWS, índice de choque) y código rojo si hay hemorragia.
- **Nivel 4:** subespecialidad correspondiente, listas de verificación, informe y firma.

### Radiología

- **Nivel 1:** foto o RX impresa descrita por el médico; el visor abre PNG/JPG. Si no hay modelo de visión, el informe **declara** que no leyó píxeles.
- **Nivel 2:** carga DICOM, desidentificación, ventana/nivel y calidad técnica.
- **Nivel 3:** lista de trabajo, medidas, alertas de urgencia y acuse antes de firmar.
- **Nivel 4:** visor completo, informe editable, comunicación de hallazgo crítico, firma inmutable, enmienda y exportación.

## Cómo grabar

1. Usar datos ficticios. Nunca pacientes reales.
2. Empezar cada clip con el nivel: “Nivel 1 · puesto de salud · sin laboratorio”.
3. Mostrar el campo vacío y la recomendación que aparece por ese vacío.
4. Cerrar con la firma del médico y el aviso de borrador.
5. En clips con Localmed Consultorio, dejar visible **Built with Llama**.
6. Resolución 1920×1080, UI en español, sin prisa en los clics.

## Orden de publicación sugerido

1. Arranque offline + modelo según el equipo.
2. Medicina Interna niveles 1 y 4 (el contraste vende).
3. Pediatría nivel 1 (peso obligatorio).
4. Ginecología nivel 1 y 3 (alarma materna).
5. Cirugía nivel 1 (remisión).
6. Radiología nivel 2 y 4 (visor).
7. El resto de niveles como biblioteca de capacitación.

## Texto de cierre para todos los videos

> Localmed funciona sin internet. En el primer nivel le dice qué hacer con lo que tiene y cuándo remitir. En el cuarto nivel usa laboratorio, imágenes y todos los módulos. El médico revisa y firma. Built with Llama cuando el equipo usa Localmed Consultorio.
