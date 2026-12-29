# Videos comerciales de Localmed

Guiones y storyboards de las demos de cada módulo. Los MP4 no se versionan: se generan con `scripts/record-demos` y se entregan como artefactos.

## Qué muestran

Cada video recorre el uso real de la interfaz:

1. Abrir el módulo.
2. Completar la consulta guiada con un caso ficticio.
3. Ver banderas o alertas.
4. Calcular escalas.
5. Analizar, revisar el borrador y exportar.

Cuando el flujo lo permite, el mismo síndrome se muestra primero en un **puesto o hospital de primer nivel** (pocos recursos) y después en **cuarto nivel** (laboratorio, imagen y mayor complejidad).

## Nivel de atención

Localmed **todavía no adapta** las recomendaciones al nivel de atención. No hay selector de primer a cuarto nivel, ni un inventario de recursos (laboratorio, imagen, oxígeno, quirófano, medicamentos). El médico puede escribir esa limitación en la enfermedad actual o en laboratorios, pero el plan sugerido no cambia de forma automática.

Una función mínima, si se construye después, podría ser:

- Un selector **Nivel de atención: 1, 2, 3 o 4** en la consulta y en Radiología.
- Casillas de recursos disponibles: laboratorio básico, gases, RX, ecografía, TC, oxígeno, quirófano, UCI, sulfato de magnesio, antibiótico IV.
- El mismo caso produce dos planes: **qué hacer ahora con lo disponible** (estabilizar, tratar, observar) y **cuándo y cómo referir**.
- En primer nivel, ocultar o marcar como “no disponible aquí” estudios y fármacos de alta complejidad, y priorizar traslado seguro.
- En cuarto nivel, mostrar el estudio completo y el manejo definitivo.

Hasta entonces, estos videos muestran el producto tal como está.

## Videos

| Archivo | Contenido |
| :--- | :--- |
| `localmed_demo_overview.mp4` | Recorrido general de 60–90 s |
| `localmed_demo_medicina_interna.mp4` | Medicina Interna |
| `localmed_demo_cirugia_general.mp4` | Cirugía General |
| `localmed_demo_radiologia.mp4` | Radiología, carga y vista previa |
| `localmed_demo_pediatria.mp4` | Pediatría |
| `localmed_demo_ginecologia_obstetricia.mp4` | Ginecología y Obstetricia |

Tarjeta inicial: **Localmed — IA médica 100% offline**.
Cierre: **Herramienta de apoyo a la decisión clínica; no reemplaza el juicio médico**.

Todos los pacientes son ficticios. La grabación usa el modo demostración, sin modelo GGUF instalado.
