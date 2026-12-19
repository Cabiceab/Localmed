# Definición de Features — Módulo de Radiología (MVP)
## Software de IA Médica Local (*On-Premise / Offline*)

**Versión:** 1.0 (Borrador de definición de MVP)  
**Fecha:** 19 de diciembre de 2026  
**Alcance del documento:** Especificación funcional, clínica y de integración local para el módulo de Radiología dentro del ecosistema de IA médica local (junto a módulos como Medicina Interna y Cirugía General).

> **Aviso de alcance clínico y regulatorio:** El módulo de Radiología descrito en este documento es una herramienta de **apoyo a la interpretación preliminar, correlación clínica y redacción de borradores de informes**. **No es un dispositivo médico diagnóstico autónomo** ni sustituye el criterio clínico o radiológico. Todo borrador generado debe ser revisado, ajustado si corresponde y firmado por un médico o radiólogo habilitado antes de incorporarse a la historia clínica o orientar una conducta.

---

## 1. Objetivo y alcance del MVP

### 1.1 Objetivo general
Proveer un módulo de inteligencia artificial que opere **100 % en local (*on-premise* y sin conexión a internet)** para asistir a médicos generales, especialistas y radiólogos en la lectura preliminar de imágenes diagnósticas frecuentes, su correlación con los datos clínicos del paciente y la generación de borradores estructurados de informes radiológicos, reduciendo la carga operativa de documentación y ayudando a priorizar posibles hallazgos urgentes.

### 1.2 Principios rectores del MVP
- **Humano en el control (*Human-in-the-Loop*):** La IA propone una descripción estructurada y un borrador editable; la responsabilidad diagnóstica y la firma final recaen exclusivamente en el profesional de la salud.
- **Privacidad por diseño:** Ninguna imagen, metadato DICOM ni dato clínico sale del equipo o de la red local de la institución.
- **Enfoque pragmático de alto impacto:** Priorizar las modalidades de radiografía convencional de mayor volumen en urgencias, consulta externa y hospitalización antes de abordar estudios complejos o volumétricos.
- **Interoperabilidad desacoplada:** Integrarse como un módulo independiente con contrato de API local claro, capaz de intercambiar información estructurada con otros módulos del ecosistema (por ejemplo, Medicina Interna y Cirugía General).

### 1.3 Qué entra en el MVP y qué queda fuera

| Dimensión | Incluido en el MVP | Fuera de alcance del MVP (Fases posteriores) |
| :--- | :--- | :--- |
| **Modalidades de imagen** | Radiografía convencional (RX) de tórax, RX de abdomen simple y RX ósea/extremidades básica. *(Ecografía básica estática únicamente como extensión opcional en fase 1.5).* | Tomografía computarizada (TC), resonancia magnética (RM), mamografía, fluoroscopia, estudios contrastados dinámicos y medicina nuclear. |
| **Tipo de procesamiento** | Imágenes 2D estáticas (una o varias proyecciones del mismo estudio). | Volúmenes 3D multi-corte (series completas de TC/RM) y secuencias de video (*cine-loops* de ecografía). |
| **Rol clínico** | Apoyo en descripción sistemática, listado de hallazgos sospechosos, banderas de urgencia, correlato clínico y borrador de informe editable. | Diagnóstico autónomo, firma automática, emisión de órdenes médicas o prescripción directa. |
| **Comparación temporal** | Campo de texto/referencia para que el médico indique comparación con un estudio previo local o adjunte informe previo como texto. | Comparación automática píxel a píxel entre estudios históricos y cuantificación volumétrica de progresión. |
| **Integración externa** | Ingesta local vía servidor DICOM local (p. ej., Orthanc), carpeta vigilada o carga manual; API local REST/gRPC; exportación a PDF/DOCX/TXT/JSON. | Integración bidireccional certificada HL7/FHIR con múltiples historias clínicas electrónicas (HCE) comerciales y envío automático de DICOM Structured Report (SR) a PACS externos. |
| **Operación** | Ejecución 100 % local (*offline*) en estación de trabajo o servidor institucional. | Inferencia en la nube, entrenamiento continuo automático en producción con datos de pacientes. |

---

## 2. Entradas del módulo

El módulo debe aceptar tanto imágenes médicas estándar como un mínimo de contexto clínico para evitar interpretaciones aisladas del cuadro del paciente.

### 2.1 Tipos de imagen soportados

| Formato | Uso esperado en el MVP | Consideraciones técnicas |
| :--- | :--- | :--- |
| **DICOM (`.dcm`)** | Formato preferido cuando la institución cuenta con PACS, modalidad digital o servidor Orthanc local. | Preservación de escala de grises de alta profundidad de bits (12–16 bits), lectura de ventana/nivel (*Window Center / Window Width*), soporte de múltiples proyecciones en un mismo estudio y lectura de metadatos estándar (modalidad, proyección, lateralidad, fecha). |
| **PNG / JPG (`.png`, `.jpg`, `.jpeg`)** | Formato de contingencia cuando el médico importa imágenes exportadas manualmente o desde equipos sin integración DICOM directa. | Aceptado con advertencia visible de *"Imagen no DICOM: posible pérdida de rango dinámico o metadatos"*. No se recomiendan fotografías de pantalla tomadas con celular; el sistema debe advertir si detecta baja calidad o artefactos severos. |

**Validaciones automáticas de entrada:**
- Verificación de integridad del archivo y formato válido.
- Chequeo básico de calidad: resolución mínima aceptable, detección de imagen en blanco/negro extremo, recorte severo o imagen no correspondiente a una radiografía.
- Gestión de múltiples vistas: permitir agrupar en un mismo análisis hasta 2–4 proyecciones del mismo estudio (por ejemplo, PA + lateral de tórax; bipedestación + decúbito de abdomen; AP + lateral + oblicua de muñeca).

### 2.2 Datos clínicos mínimos

| Campo | Requisito en MVP | Descripción y utilidad clínica |
| :--- | :--- | :--- |
| **Edad y sexo** | Obligatorio | Cambian significativamente la probabilidad previa de hallazgos (p. ej., cardiomegalia, fracturas por fragilidad, patología infecciosa vs. degenerativa). |
| **Motivo de consulta / Sospecha clínica** | Obligatorio | Permite evaluar coherencia o discrepancias entre la hipótesis del médico tratante y lo observado en la imagen. |
| **Síntomas principales y tiempo de evolución** | Recomendado (texto libre corto o etiquetas) | Fundamental para diferenciar cuadros agudos (horas/días) de procesos crónicos o secuelares. |
| **Antecedentes relevantes** | Opcional | Cirugías previas (p. ej., adherencias en abdomen), EPOC, falla cardíaca, trauma reciente, inmunosupresión, anticoagulación, neoplasias. |
| **Signos vitales y laboratorios clave** | Opcional | Fiebre, saturación de O₂, leucocitosis, PCR, lactato, dímero D, creatinina; enriquecen el correlato clínico y el orden de diferenciales. |
| **Informe o hallazgo previo (texto)** | Opcional | Permite redactar la sección de *Comparación* cuando existe un estudio anterior disponible en local. |

### 2.3 Metadatos del estudio
- **Tipo de estudio y región anatómica:** Tórax, abdomen o extremidad/región ósea específica.
- **Proyección(es) y lateralidad:** PA, AP, lateral, decúbito supino, bipedestación, oblicua; derecho/izquierdo/bilateral.
- **Fecha y hora de adquisición del estudio** (extraída de DICOM o ingresada localmente).
- **Identificador interno pseudonimizado** del paciente/episodio (p. ej., código interno local, evitando exponer datos identificables en logs o capas de inferencia).

---

## 3. Features de apoyo en interpretación de imágenes comunes

### 3.1 Priorización de estudios para el MVP

| Prioridad | Estudio / Modalidad | Justificación de prioridad para el MVP |
| :--- | :--- | :--- |
| **P1 (Core)** | **RX de tórax** (PA, AP y lateral) | Es el estudio radiológico de mayor volumen en urgencias, consulta externa y hospitalización. Tiene alto impacto en decisiones inmediatas (infección respiratoria, congestión/falla cardíaca, derrame pleural, neumotórax) y alimenta directamente al módulo de Medicina Interna. |
| **P2 (Core)** | **RX de abdomen simple** (bipedestación y decúbito supino) | Muy frecuente en la valoración inicial del dolor abdominal agudo en primer y segundo nivel. Permite detectar señales de alarma quirúrgica (neumoperitoneo, signos de obstrucción intestinal) y se articula directamente con Cirugía General y Medicina Interna. |
| **P3 (Core)** | **RX ósea / extremidades básica** (muñeca, mano, antebrazo, tobillo, pie, pierna, hombro/clavícula en proyecciones estándar) | Alta demanda en urgencias de trauma leve y moderado. Un apoyo sistemático ayuda a reducir fracturas o luxaciones inadvertidas en turnos de alta carga asistencial. |
| **P4 (Opcional / Fase 1.5)** | **Ecografía básica dirigida** (imágenes estáticas seleccionadas: p. ej., líquido libre abdominal o vesícula biliar) | Se deja fuera del núcleo mínimo inicial (o como módulo experimental en fase 1.5) porque la ecografía es altamente operador-dependiente, exige evaluación dinámica (*cine-loops*) y presenta gran variabilidad de planos, lo que incrementa el riesgo de falsos negativos si se evalúan solo capturas aisladas. |

### 3.2 Capacidades de descripción, checklist y salidas por tipo de estudio

Para todos los estudios, el módulo entrega **tres niveles de salida claramente diferenciados**:
1. **Descripción estructurada:** Observaciones anatómicas neutras siguiendo un checklist sistemático.
2. **Hallazgos sospechosos / relevantes:** Alteraciones detectadas con localización aproximada, severidad descriptiva y nivel cualitativo de confianza (*alto / moderado / bajo*).
3. **Banderas de urgencia (*Red Flags*):** Señales que sugieren potencial compromiso vital o necesidad de valoración prioritaria inmediata.

#### A. Radiografía de tórax (PA / AP y lateral)
- **Hallazgos que debe poder describir:**
  - *Parénquima pulmonar:* consolidación / opacidad alveolar (con o sin broncograma aéreo sugerido), patrón intersticial o reticular, atelectasias laminares o segmentarias, nódulos o masas sospechosas, hiperinsuflación.
  - *Pleura:* derrame pleural (borramiento de ángulo costofrénico, signo del menisco), neumotórax (línea pleural visceral con ausencia de trama vascular periférica), engrosamiento pleural.
  - *Silueta cardiomediastínica:* cardiomegalia (estimación visual del índice cardiotorácico en proyección PA), ensanchamiento mediastinal sospechoso, prominencia hiliar.
  - *Signos de congestión pulmonar:* redistribución vascular cefálica, edema intersticial o alveolar perihiliar.
  - *Otras estructuras:* elevación o aplanamiento hemidiafragmático, aire libre subdiafragmático incidental, fracturas costales evidentes, presencia y posición aparente de dispositivos (tubo endotraqueal, catéter venoso central, sonda nasogástrica, marcapasos, tubo a tórax).
- **Checklist sistemático de lectura:**
  1. Calidad técnica (proyección PA vs. AP, rotación, inspiración, penetración).
  2. Vía aérea (tráquea central o desviada, bronquios principales).
  3. Parénquima pulmonar (comparación simétrica por campos superior, medio e inferior; zonas ocultas retrocardíacas y retrocostales).
  4. Pleura y ángulos costofrénicos y cardiofrénicos.
  5. Silueta cardíaca, hilios y mediastino.
  6. Diafragma y cámara gástrica / espacio subdiafragmático.
  7. Marco óseo visible y tejidos blandos.
  8. Dispositivos médicos y material de soporte (si están presentes).
- **Banderas de urgencia típicas:**
  - Sospecha de neumotórax (especialmente extenso o con desplazamiento mediastinal).
  - Sospecha de aire libre subdiafragmático (neumoperitoneo).
  - Ensanchamiento mediastinal agudo en contexto de dolor torácico o trauma.
  - Posible mala posición evidente de tubo endotraqueal o catéter central.
  - Derrame pleural masivo con desplazamiento contralateral.

#### B. Radiografía de abdomen simple (bipedestación y decúbito supino)
- **Hallazgos que debe poder describir:**
  - *Patrón de gas intestinal:* dilatación de asas de intestino delgado (válvulas conniventes, localización central) o colon (haustras, localización periférica), niveles hidroaéreos escalonados en bipedestación, ausencia o disminución de gas distal en ampolla rectal, signos sugestivos de íleo adinámico vs. patrón obstructivo.
  - *Aire extraluminal:* neumoperitoneo (aire libre subdiafragmático en bipedestación o signos indirectos en decúbito), aerobilia o gas en pared intestinal (neumatosis) si es evidente.
  - *Contenido colónico:* fecaloma o sobrecarga fecal marcada.
  - *Calcificaciones y cuerpos extraños:* imágenes radiopacas proyectadas en trayecto renal/ureteral/vesical, hipocondrio derecho (litiasis biliar calcificada), calcificaciones vasculares o flebolitos, cuerpos extraños radiopacos ingeridos o retenidos.
  - *Tejidos blandos y marco óseo:* borramiento aparente de líneas del psoas, visceromegalia grosera por desplazamiento de asas, alteraciones óseas evidentes en columna lumbar o pelvis visible.
- **Checklist sistemático de lectura:**
  1. Calidad técnica y proyecciones disponibles (bipedestación/decúbito, inclusión de cúpulas diafragmáticas y sínfisis púbica).
  2. Distribución y calibre del gas en estómago, intestino delgado y colon.
  3. Búsqueda dirigida de aire libre extraluminal (espacio subdiafragmático, signo de Rigler si es sugerido).
  4. Siluetas de órganos sólidos y líneas del psoas.
  5. Calcificaciones anormales o cuerpos extraños radiopacos.
  6. Estructuras óseas visibles (columna lumbosacra, pelvis, caderas proximales) y bases pulmonares incluidas.
- **Banderas de urgencia típicas:**
  - Sospecha de neumoperitoneo (perforación de víscera hueca).
  - Signos marcados de obstrucción intestinal mecánica (múltiples niveles hidroaéreos escalonados y dilatación significativa de asas).
  - Sospecha de vólvulo colónico (imagen en "grano de café" o marcada dilatación cecal/sigmoidea).
  - Cuerpo extraño radiopaco de alto riesgo (p. ej., pila de botón o elemento cortopunzante).

#### C. Radiografía ósea / extremidades básica
- **Hallazgos que debe poder describir:**
  - *Trazos de fractura:* interrupción cortical, localización anatómica (epífisis, metáfisis, diáfisis), patrón básico (transversa, oblicua, espiral, conminuta, impactada), compromiso intraarticular aparente.
  - *Alineación:* desplazamiento, angulación, acortamiento, luxación o subluxación articular.
  - *Signos indirectos:* aumento de volumen de tejidos blandos, derrame articular o elevación de almohadillas grasas (p. ej., en codo).
  - *Otras alteraciones evidentes:* cambios degenerativos marcados (osteofitos, pinzamiento articular), material de osteosíntesis previo y su integridad aparente, lesiones líticas o blásticas groseras.
- **Checklist sistemático de lectura (enfoque ABCS):**
  1. **A — Adecuación y Alineación:** proyecciones ortogonales suficientes (idealmente al menos dos planos) y congruencia articular.
  2. **B — *Bones* (Huesos):** seguimiento continuo de la cortical y arquitectura trabecular de cada hueso visible.
  3. **C — *Cartilage* (Espacios articulares):** amplitud, simetría y congruencia de las superficies articulares.
  4. **S — *Soft tissues* (Tejidos blandos):** edema focal, gas en tejidos blandos, cuerpos extraños radiopacos, signos de derrame.
- **Banderas de urgencia típicas:**
  - Luxación articular aguda o fractura-luxación.
  - Fractura con desplazamiento severo, angulación marcada o aparente compromiso intraarticular complejo.
  - Presencia de gas en tejidos blandos (posible fractura abierta o infección necrotizante, a correlacionar con examen físico).

---

## 4. Correlato clínico

Una radiografía aislada puede llevar a sobreinterpretaciones o falsas tranquilidades. El módulo incorpora una capa de **correlato clínico estructurado** que cruza los hallazgos visuales con los datos del paciente.

### 4.1 Cómo combina imagen y clínica
- **Contextualización demográfica y de antecedentes:** pondera hallazgos según edad, sexo y comorbilidades (por ejemplo, una silueta cardíaca prominente tiene una lectura distinta en un paciente de 74 años con antecedente de insuficiencia cardíaca y disnea progresiva frente a una proyección AP portátil en decúbito en un adulto joven sin antecedentes).
- **Integración con síntomas y evolución:** relaciona la temporalidad (fiebre y tos productiva de 4 días vs. disnea crónica de meses; dolor abdominal cólico con vómito y ausencia de deposiciones vs. estreñimiento crónico).
- **Cruce con laboratorios (cuando se proporcionan):** incorpora leucocitosis, PCR elevada, hipoxemia, lactato o alteración hidroelectrolítica para afinar el orden de los diagnósticos diferenciales.

### 4.2 Salidas del correlato clínico
1. **Evaluación de coherencia con la sospecha clínica:**
   - *Hallazgos concordantes:* la imagen respalda la hipótesis principal del médico tratante.
   - *Hallazgos parcialmente explicativos / inespecíficos:* existen alteraciones que requieren confirmación adicional o seguimiento.
   - *Discrepancia clínica-radiológica:* alerta explícita cuando la imagen no muestra lo esperado para la sospecha (p. ej., sospecha de neumonía en fase muy temprana con RX de tórax sin consolidación clara, o sospecha de fractura de escafoides con RX inicial aparentemente normal) o cuando aparece un hallazgo relevante no sospechado inicialmente.
2. **Diagnósticos diferenciales ordenados:**
   - Lista breve (típicamente 2 a 4 posibilidades) ordenada de mayor a menor plausibilidad según la combinación imagen + clínica, siempre redactada en lenguaje prudente (*"Primera posibilidad a considerar"*, *"Diagnósticos diferenciales"*).
3. **Preguntas clínicas y estudios complementarios sugeridos:**
   - Preguntas concretas para completar la anamnesis o el examen físico (p. ej., estado neurovascular distal en trauma de extremidad, antecedente de cirugías abdominales, auscultación focal, signos de irritación peritoneal).
   - Sugerencia de proyecciones faltantes (p. ej., completar con proyección lateral o bipedestación) o estudios de mayor resolución (p. ej., TC de abdomen o tórax, ecografía dirigida) cuando la radiografía simple es insuficiente o existen signos de alarma.

---

## 5. Generación de borradores de informes

### 5.1 Estructura estándar del borrador
Todo borrador generado sigue la estructura radiológica convencional utilizada en servicios de salud en Colombia:
1. **Encabezado del estudio:** identificador pseudonimizado, edad/sexo, tipo de estudio, proyecciones, fecha/hora y motivo clínico referido.
2. **Técnica y calidad:** proyecciones analizadas y limitaciones técnicas relevantes (p. ej., proyección AP portátil, leve rotación, inspiración subóptima).
3. **Comparación:** referencia a estudios previos locales si fueron suministrados, o nota estándar *"No se dispone de estudios previos para comparación"*.
4. **Hallazgos:** descripción sistemática por compartimentos anatómicos, separando claramente lo alterado de lo que luce dentro de límites normales.
5. **Impresión diagnóstica / Conclusión:** síntesis numerada, concisa y priorizada de los hallazgos relevantes en correlación con la clínica.
6. **Recomendaciones (cuando aplica):** sugerencia de correlación clínica, proyecciones adicionales, control evolutivo o valoración prioritaria ante hallazgos críticos.

### 5.2 Plantillas, lenguaje y flujo de edición
- **Plantillas por tipo de estudio:** plantillas predefinidas para RX de tórax, RX de abdomen y RX ósea/extremidades (incluyendo versión de informe normal estructurado y variantes por región), editables a nivel institucional.
- **Lenguaje clínico adecuado:** español médico claro y preciso, evitando afirmaciones diagnósticas categóricas cuando la radiografía no es definitiva (uso de expresiones como *"opacidad compatible con"*, *"hallazgos sugestivos de"*, *"a correlacionar con evolución clínica"*).
- **Edición por el profesional:** interfaz de edición por bloques que permite modificar cualquier frase, aceptar o eliminar hallazgos sugeridos, agregar notas propias y copiar o exportar el documento final.
- **Marcado obligatorio de borrador IA:** todo borrador sin firmar debe mostrar un banner y marca de agua/encabezado visible: **`[BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y VALIDACIÓN MÉDICA]`**. Esta etiqueta solo se retira tras la acción explícita de validación y firma del profesional autenticado.
- **Trazabilidad completa:** el sistema conserva de manera interna el borrador original de la IA, el informe final validado, el identificador del usuario que revisó/firmó, la fecha/hora, la plantilla empleada y la versión del modelo local utilizado.

---

## 6. Seguridad, calidad y privacidad

### 6.1 Manejo de incertidumbre y calidad insuficiente
- **Respuesta explícita de "No concluyente":** si la imagen tiene baja resolución, recorte anatómico, movimiento severo, sub/sobreexposición extrema o hallazgos ambiguos, el módulo debe abstenerse de forzar una interpretación y mostrar *"Estudio técnicamente limitado / Hallazgo no concluyente; se requiere valoración directa y eventual repetición o proyección complementaria"*.
- **Confianza cualitativa, no porcentajes engañosos:** expresar la certeza en categorías cualitativas (*alta / moderada / baja*) acompañadas de la razón (p. ej., limitación por proyección AP en decúbito), evitando mostrar porcentajes no calibrados que puedan inducir exceso de confianza (*automation bias*).

### 6.2 Alertas de hallazgos críticos
- Cuando el análisis detecte una posible bandera de urgencia (neumotórax, neumoperitoneo, luxación aguda, mala posición de dispositivo invasivo), la interfaz debe mostrar una **alerta visual destacada** en la parte superior del resultado y exigir un clic de confirmación de lectura por parte del médico antes de cerrar el caso.

### 6.3 Privacidad y operación 100 % local
- **Cero dependencia de la nube:** todo el procesamiento (lectura DICOM, preprocesamiento, inferencia de IA, generación del informe y almacenamiento) ocurre en la máquina local o servidor *on-premise* de la institución.
- **Anonimización / pseudonimización:** utilidad integrada para depurar etiquetas DICOM con datos personales identificables (nombre, documento, fecha de nacimiento exacta) antes de pasar la imagen al motor de inferencia o al generar paquetes de soporte/auditoría.
- **Almacenamiento seguro:** base de datos y repositorio local cifrados en reposo, control de acceso por usuario/rol y cumplimiento con los principios locales de protección de datos personales y custodia de historia clínica.

### 6.4 Registro de auditoría (*Audit Log*)
Cada ejecución registra localmente (en formato inmutable o solo anexable):
- `study_id` pseudonimizado y marca de tiempo.
- Usuario autenticado que solicitó el análisis.
- Tipo de estudio, número de imágenes y hash de los archivos de entrada.
- Versión exacta del módulo y del modelo local ejecutado.
- Banderas de urgencia disparadas y confirmación de lectura.
- Diferencia (*diff*) o referencia entre borrador IA y versión firmada final.

### 6.5 Limitaciones conocidas (visibles para el usuario)
- Sensibilidad limitada en hallazgos sutiles, lesiones pequeñas (< 1 cm), fracturas no desplazadas ocultas o neumonías en fases muy iniciales.
- Dependencia directa de la calidad técnica de la radiografía y de la completitud de los datos clínicos suministrados.
- No validado para población pediátrica compleja ni para estudios de alta complejidad (TC, RM, mamografía) en esta versión MVP.
- **Metas de calidad a validar (no resultados actuales):** antes del despliegue clínico amplio, el módulo deberá validarse en un piloto local controlado midiendo, como *metas a validar*: concordancia de hallazgos principales frente a lectura de radiólogos de referencia, sensibilidad en banderas de urgencia definidas, tasa de ediciones sustanciales requeridas en los borradores y ahorro percibido en tiempo de redacción.

---

## 7. Integración local (arquitectura agnóstica al stack)

El módulo se diseña como un servicio local autocontenido y agnóstico al stack específico de la aplicación principal, de modo que pueda conectarse tanto a una interfaz de escritorio como a una aplicación web local o a los demás módulos de especialistas.

### 7.1 Arquitectura local propuesta

```text
+---------------------------------------------------------------------------------+
|                         RED LOCAL / EQUIPO ON-PREMISE                           |
|                                                                                 |
|  [Fuentes de imagen]                                                            |
|   - PACS / Modalidad DICOM ---> [Servidor DICOM local (ej. Orthanc)]            |
|   - Carpeta vigilada (watch) --+                                                |
|   - Carga manual (UI) ---------+                                                |
|                                |                                                |
|                                v                                                |
|  +---------------------------------------------------------------------------+  |
|  |                    MÓDULO DE RADIOLOGÍA (Servicio Local)                  |  |
|  |                                                                           |  |
|  |  1. Ingesta & Preprocesamiento   2. Motor de Inferencia Local (Pluggable) |  |
|  |     - Lectura DICOM / PNG / JPG     - Opción A: Ollama / llama.cpp (VLM)  |  |
|  |     - Ventana/Nivel y calidad       - Opción B: ONNX Runtime (vision) +   |  |
|  |     - Anonimización DICOM             LLM local para correlato e informe  |  |
|  |                                                                           |  |
|  |  3. Motor de Correlato & Plantillas   4. Auditoría & Almacenamiento Local |  |
|  |     - Reglas de checklist y alertas      - SQLite / PostgreSQL local      |  |
|  |     - Plantillas por estudio             - Cifrado en reposo + logs       |  |
|  +---------------------------------------------------------------------------+  |
|             | (API REST/HTTP o gRPC en localhost / LAN)                         |
|             +--------------------+-----------------------+                      |
|             v                    v                       v                      |
|   [UI Clínica Local]    [Módulos Especialistas]    [Exportación Local]          |
|   - Visor + Editor      - Medicina Interna         - PDF firmado / DOCX         |
|   - Revisión y firma    - Cirugía General          - TXT / JSON estructurado    |
|                         (Consumo de JSON clínico)  - (Futuro: HL7/FHIR/SR)      |
+---------------------------------------------------------------------------------+
```

```mermaid
flowchart LR
    A[PACS / Modalidad] --> B[Servidor DICOM Local - ej. Orthanc]
    W[Carpeta vigilada / Carga manual] --> P[Preprocesamiento & Anonimización]
    B --> P
    P --> I[Motor de Inferencia Local<br/>Ollama / llama.cpp / ONNX Runtime]
    I --> C[Correlato Clínico & Plantillas]
    C --> API[API Local REST / gRPC]
    C --> DB[(BD Local Cifrada + Audit Log)]
    API --> UI[UI Clínica: Visor, Editor y Firma]
    API --> MI[Módulo Medicina Interna]
    API --> CG[Módulo Cirugía General]
    API --> EXP[Exportación: PDF / DOCX / TXT / JSON]
```

### 7.2 Opciones de runtime de modelos locales
La capa de inferencia debe implementarse detrás de una interfaz interna (*adapter*) para permitir cambiar modelos sin reescribir la lógica clínica:
- **Opción 1 (VLM local unificado):** un modelo visión-lenguaje médico o general ajustado ejecutado vía **Ollama** o **llama.cpp**, capaz de recibir imagen(es) + contexto clínico y devolver estructura JSON.
- **Opción 2 (Pipeline híbrido especializado):** un modelo de visión ligero en **ONNX Runtime** (para clasificación/detección rápida de hallazgos y banderas rojas en RX) combinado con un **LLM local** (vía `llama.cpp` / Ollama) para el correlato clínico y la redacción del informe. Esta opción suele ofrecer mejor control en equipos sin GPU de alta gama.

### 7.3 Contrato de API del módulo (REST local)

| Método y Endpoint | Propósito |
| :--- | :--- |
| `GET /api/v1/radiology/health` | Verifica estado del servicio, modelos locales cargados y disponibilidad de hardware (CPU/GPU). |
| `POST /api/v1/radiology/analyze` | Recibe imagen(es) (referencia DICOM/Orthanc o archivo local) + datos clínicos; retorna checklist, hallazgos, banderas de urgencia, correlato clínico y borrador de informe. |
| `POST /api/v1/radiology/report/draft` | Regenera o ajusta el borrador de informe usando una plantilla específica o hallazgos editados por el médico. |
| `PUT /api/v1/radiology/report/{study_id}/validate` | Registra la revisión del médico, guarda el texto final editado, retira la etiqueta de borrador IA y graba la firma en el log de auditoría. |
| `GET /api/v1/radiology/studies/{study_id}` | Consulta el estado del estudio, su JSON clínico estructurado (útil para otros módulos) y enlaces a exportaciones locales. |
| `POST /api/v1/radiology/export/{study_id}` | Genera exportación en `pdf`, `docx`, `txt` o `json`. |

#### Ejemplo de Request JSON (`POST /api/v1/radiology/analyze`)
```json
{
  "study_id": "EST-2026-000142",
  "study_type": "rx_torax",
  "views": [
    {
      "projection": "PA",
      "source_type": "dicom",
      "local_path": "/local_data/studies/EST-2026-000142/view_pa.dcm"
    },
    {
      "projection": "LATERAL",
      "source_type": "dicom",
      "local_path": "/local_data/studies/EST-2026-000142/view_lat.dcm"
    }
  ],
  "clinical_context": {
    "age": 62,
    "sex": "M",
    "chief_complaint": "Tos con expectoración verdosa y fiebre de 4 días",
    "clinical_suspicion": "Neumonía adquirida en la comunidad",
    "history": ["Hipertensión arterial controlada", "Exfumador"],
    "vitals_and_labs": {
      "temperature_c": 38.6,
      "spo2_percent": 92,
      "wbc_per_mm3": 14800,
      "crp_mg_l": 95
    }
  },
  "options": {
    "anonymize_dicom": true,
    "report_template": "rx_torax_estandar_co",
    "language": "es-CO"
  }
}
```

#### Ejemplo de Response JSON (`200 OK`)
```json
{
  "study_id": "EST-2026-000142",
  "status": "draft_ready",
  "ai_draft_banner": "BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y VALIDACIÓN MÉDICA",
  "model_metadata": {
    "module_version": "0.1.0-mvp",
    "inference_runtime": "local-adapter",
    "model_id": "local-med-vision-v1",
    "processed_offline": true,
    "timestamp_local": "2026-12-19T16:40:00-05:00"
  },
  "image_quality": {
    "adequate": true,
    "notes": ["Proyecciones PA y lateral completas", "Inspiración adecuada", "Sin rotación significativa"]
  },
  "urgent_flags": [],
  "findings": [
    {
      "region": "parenquima_pulmonar",
      "description": "Opacidad alveolar consolidativa en lóbulo inferior derecho con posible broncograma aéreo.",
      "laterality": "derecho",
      "suspicious": true,
      "confidence": "alta"
    },
    {
      "region": "pleura",
      "description": "Leve borramiento del ángulo costofrénico posterior derecho en proyección lateral, compatible con mínimo derrame paraneumónico a correlacionar.",
      "laterality": "derecho",
      "suspicious": true,
      "confidence": "moderada"
    }
  ],
  "clinical_correlation": {
    "coherence_with_suspicion": "concordante",
    "summary": "La consolidación basal derecha es concordante con la sospecha de neumonía adquirida en la comunidad en el contexto de fiebre, tos productiva, leucocitosis y PCR elevada.",
    "ordered_differentials": [
      "Neumonía bacteriana adquirida en la comunidad (primera posibilidad a considerar)",
      "Neumonitis inflamatoria o broncoaspiración (si existe antecedente no referido)",
      "Atelectasia lobar o proceso obstructivo subyacente (a descartar si no resuelve en control)"
    ],
    "suggested_questions_or_studies": [
      "Confirmar estado de oxigenación y criterios clínicos de severidad (p. ej., CURB-65) para definir manejo ambulatorio vs. hospitalario.",
      "Considerar RX de tórax de control posterior a resolución clínica en paciente exfumador de >60 años para verificar aclaramiento completo."
    ]
  },
  "report_draft": {
    "technique": "Radiografía de tórax en proyecciones posteroanterior (PA) y lateral derecha de adecuada calidad técnica.",
    "comparison": "No se dispone de estudios previos para comparación.",
    "findings_text": "Se observa opacidad alveolar de aspecto consolidativo en base pulmonar derecha (lóbulo inferior), con leve borramiento del ángulo costofrénico posterior derecho en la vista lateral. Pulmón izquierdo sin consolidaciones evidentes. No se identifican signos de neumotórax. Silueta cardiomediastínica de tamaño y configuración habituales. Tráquea central. Estructuras óseas visibles sin lesiones agudas evidentes.",
    "impression": "1. Consolidación en lóbulo inferior derecho, en el contexto clínico referido compatible con proceso infeccioso neumónico.\n2. Mínimo borramiento del ángulo costofrénico posterior derecho, sugestivo de escaso derrame pleural asociado.",
    "recommendations": "Correlacionar con evolución clínica y escala de severidad. Valorar control radiográfico posterior a tratamiento dada edad y antecedente de tabaquismo."
  }
}
```

### 7.4 Flujo de datos local
1. **Ingesta:** El médico carga el estudio desde la UI o el módulo lo recibe desde Orthanc / carpeta vigilada.
2. **Preprocesamiento y anonimización:** Se validan formato y calidad, se ajustan ventana/nivel DICOM y se remueven identificadores personales antes de la inferencia.
3. **Inferencia local:** El runtime local procesa la(s) imagen(es) y el contexto clínico en memoria local.
4. **Postprocesamiento clínico:** Se aplican reglas de checklist, detección de banderas de urgencia y plantilla del informe.
5. **Revisión y firma:** El médico visualiza la imagen junto al borrador marcado como IA, edita lo necesario, confirma lectura de alertas críticas si existen y firma el informe.
6. **Persistencia y distribución interna:** Se guarda el registro de auditoría, se exporta el informe (PDF/DOCX/TXT/JSON) y, si aplica, se comparte el JSON estructurado con otros módulos locales.

### 7.5 Consideraciones de hardware
Sin comprometerse con un proveedor específico, el diseño contempla dos perfiles de despliegue local:
- **Perfil estación de trabajo estándar (CPU + RAM):** Pensado para consultorios o puestos sin GPU dedicada. Requiere procesador moderno multinúcleo, memoria RAM holgada (recomendable 16–32 GB según cuantización del modelo) y disco SSD. Adecuado para modelos ligeros cuantizados o pipeline híbrido ONNX + LLM compacto, aceptando tiempos de respuesta moderados.
- **Perfil estación/servidor con GPU local:** Pensado para urgencias o clínicas con mayor volumen. Una GPU dedicada con VRAM suficiente (p. ej., 8–24 GB según el modelo VLM elegido) reduce notablemente la latencia de análisis y permite ejecutar modelos visión-lenguaje de mayor capacidad para múltiples usuarios en la red local.

### 7.6 Empaquetado para software descargable
- **Instalador autocontenido:** distribución como paquete instalable local (por ejemplo, aplicación de escritorio con servicio embebido o conjunto de contenedores locales Docker/Podman gestionados por un instalador asistido), sin requerir configuración manual compleja por parte del médico.
- **Estrategia de modelos *offline*:**
  - *Instalador ligero + descarga única inicial:* el instalador descarga los pesos del modelo una sola vez durante la instalación (con verificación criptográfica SHA-256) y luego opera 100 % sin conexión.
  - *Instalador completo offline (USB/ISO):* opción para sedes rurales o instituciones con internet restringido, donde los pesos del modelo vienen preempaquetados.
- **Actualizaciones controladas:** las actualizaciones de software o modelos nunca se aplican automáticamente sin consentimiento; requieren descarga/instalación explícita y registran la nueva versión en el log de auditoría.

### 7.7 Comunicación con otros módulos del ecosistema
El módulo de Radiología expone su salida JSON estructurada en el bus local (`localhost` o red interna) para integrarse de forma nativa con los demás módulos del software:
- **Con Medicina Interna:** transfiere hallazgos estructurados de RX de tórax (consolidación, derrame pleural, signos de congestión/cardiomegalia) y el correlato clínico, permitiendo al módulo de Medicina Interna incorporarlos en el análisis integral del paciente, cálculos de severidad o notas de evolución hospitalaria.
- **Con Cirugía General:** transfiere alertas prioritarias y hallazgos de RX de abdomen (niveles hidroaéreos, dilatación de asas, neumoperitoneo) para apoyar la estratificación de abdomen agudo y la documentación preoperatoria.
- **Principio de desacoplamiento:** los demás módulos reciben únicamente hallazgos etiquetados con su estado (`draft` vs. `validated_by_physician`), de modo que ningún otro módulo tome un borrador no validado como informe definitivo.

---

## 8. Ejemplos concretos (Casos ficticios ilustrativos)

> **Nota importante:** Los tres casos presentados a continuación son **casos de ejemplo completamente ficticios**, creados únicamente para ilustrar el formato de entrada, el análisis estructurado, el correlato clínico y el borrador de informe esperado del módulo en el MVP.

---

### Caso de Ejemplo Ficticio 1: RX de tórax — Neumonía adquirida en la comunidad

#### 1) Entrada al módulo
- **Descripción de la imagen (ficticia):** RX de tórax en proyecciones PA y lateral derecha (formato DICOM, buena inspiración, sin rotación). Se aprecia una opacidad alveolar bien definida en la base pulmonar derecha que respeta parcialmente el borde cardíaco derecho pero borra el contorno posterior del hemidiafragma derecho en la proyección lateral (localización en lóbulo inferior derecho). Leve borramiento del ángulo costofrénico posterior derecho. Pulmón izquierdo limpio, silueta cardíaca normal, sin neumotórax.
- **Datos clínicos ingresados:**
  - Paciente masculino de 62 años.
  - Motivo / sospecha clínica: tos productiva con esputo verdoso, fiebre de 38,6 °C y malestar general de 4 días de evolución; sospecha de neumonía adquirida en la comunidad.
  - Antecedentes: hipertensión arterial controlada, exfumador (20 paquetes/año, suspendió hace 5 años).
  - Signos vitales / laboratorios: SpO₂ 92 % al ambiente, FR 22 rpm, leucocitos 14.800/mm³ con neutrofilia, PCR 95 mg/L.

#### 2) Salida de interpretación
- **Calidad técnica:** Adecuada (PA y lateral completas).
- **Checklist sistemático:** Vía aérea central; parénquima con consolidación en lóbulo inferior derecho; pleura con mínimo borramiento del ángulo costofrénico posterior derecho; silueta cardiomediastínica normal; sin neumotórax ni dispositivos invasivos.
- **Hallazgos sospechosos:**
  - Consolidación alveolar en lóbulo inferior derecho *(confianza: alta)*.
  - Posible mínimo derrame pleural paraneumónico derecho *(confianza: moderada)*.
- **Banderas de urgencia:** Ninguna bandera crítica mecánica (sin neumotórax ni derrame masivo); *nota clínica:* la SpO₂ de 92 % amerita valoración de requerimiento de oxígeno suplementario por el médico tratante.

#### 3) Correlato clínico
- **Coherencia con la sospecha:** **Concordante.** Los hallazgos radiológicos apoyan de manera directa la sospecha de neumonía adquirida en la comunidad.
- **Diferenciales ordenados:**
  1. Neumonía bacteriana adquirida en la comunidad (primera posibilidad).
  2. Neumonitis aspirativa (si existieran factores de riesgo no consignados).
  3. Proceso obstructivo endobronquial con neumonía posobstructiva (a tener presente por edad y antecedente de tabaquismo si la resolución es lenta).
- **Preguntas / estudios sugeridos:** Aplicar escala clínica de severidad (p. ej., CURB-65) en coordinación con Medicina Interna; considerar RX de control en 6–8 semanas tras completar tratamiento para confirmar resolución completa dado el antecedente de tabaquismo.

#### 4) Borrador de informe generado
> **`[BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y VALIDACIÓN MÉDICA]`**  
> **Estudio:** Radiografía de tórax (proyecciones PA y lateral derecha) | **ID:** CASO-FICTICIO-001  
> **Indicación clínica:** Masculino de 62 años con fiebre, tos productiva y leucocitosis; sospecha de neumonía.  
> **Técnica:** Proyecciones PA y lateral derecha de adecuada calidad técnica e inspiración.  
> **Comparación:** No se dispone de estudios previos para comparación.  
> **Hallazgos:** Se identifica opacidad alveolar consolidativa en el lóbulo inferior derecho, asociada a discreto borramiento del ángulo costofrénico posterior derecho en la proyección lateral. El campo pulmonar izquierdo se observa adecuadamente aireado, sin consolidaciones ni lesiones nodulares evidentes. No se identifican signos de neumotórax. Silueta cardiomediastínica de tamaño y morfología dentro de límites habituales. Tráquea central. Estructuras óseas visibles sin alteraciones agudas evidentes.  
> **Impresión diagnóstica:**  
> 1. Consolidación alveolar en lóbulo inferior derecho, en el contexto clínico referido compatible con neumonía adquirida en la comunidad.  
> 2. Leve borramiento del ángulo costofrénico posterior derecho, sugestivo de escaso derrame pleural asociado.  
> **Recomendaciones:** Correlacionar con clínica y criterios de severidad. Valorar control radiográfico posterior a resolución del cuadro por edad y antecedente de tabaquismo.

---

### Caso de Ejemplo Ficticio 2: RX de abdomen simple — Probable obstrucción intestinal mecánica

#### 1) Entrada al módulo
- **Descripción de la imagen (ficticia):** RX de abdomen simple en bipedestación y decúbito supino (formato DICOM). Se observan múltiples asas de intestino delgado dilatadas de predominio central con pliegues transversales completos (válvulas conniventes). En la proyección de pie se evidencian varios niveles hidroaéreos escalonados a distintas alturas. Escaso gas en marco colónico y ausencia de gas en ampolla rectal. Cúpulas diafragmáticas visibles sin evidencia clara de aire libre subdiafragmático.
- **Datos clínicos ingresados:**
  - Paciente femenina de 54 años.
  - Motivo / sospecha clínica: dolor abdominal tipo cólico difuso, distensión abdominal, náuseas, vómito bilioso y ausencia de deposiciones ni flatos desde hace 36 horas; sospecha de obstrucción intestinal.
  - Antecedentes: laparotomía por apendicitis perforada hace 8 años.
  - Signos vitales / laboratorios: afebril (37,1 °C), FC 104 lpm, leucocitos 11.900/mm³, potasio 3,3 mEq/L.

#### 2) Salida de interpretación
- **Calidad técnica:** Adecuada (incluye cúpulas diafragmáticas en bipedestación y pelvis en decúbito).
- **Checklist sistemático:** Múltiples asas de intestino delgado dilatadas con niveles hidroaéreos escalonados; mínimo gas colónico distal; no se visualiza neumoperitoneo evidente; líneas del psoas parcialmente oscurecidas por distensión; sin calcificaciones patológicas ni cuerpos extraños radiopacos; marco óseo sin lesiones agudas.
- **Hallazgos sospechosos:**
  - Dilatación de asas de intestino delgado con múltiples niveles hidroaéreos escalonados *(confianza: alta)*.
  - Ausencia de gas distal en ampolla rectal *(confianza: alta)*.
- **Banderas de urgencia:** **`[ALERTA PRIORITARIA]`** Patrón radiológico altamente sugestivo de obstrucción mecánica de intestino delgado. Requiere valoración clínica/quirúrgica prioritaria (articulación directa con módulo de Cirugía General).

#### 3) Correlato clínico
- **Coherencia con la sospecha:** **Concordante.** El patrón de niveles hidroaéreos escalonados y distensión de intestino delgado con escaso gas distal se alinea estrechamente con el cuadro obstructivo y el antecedente quirúrgico (adherencias/bridas).
- **Diferenciales ordenados:**
  1. Obstrucción mecánica de intestino delgado secundaria a bridas/adherencias posquirúrgicas (primera posibilidad).
  2. Obstrucción intestinal de otra etiología (hernia incarcerada no evidente en placa, masa o estenosis).
  3. Íleo adinámico severo (menos probable dada la distribución escalonada y la ausencia de gas colónico distal, pero a correlacionar con electrolitos).
- **Preguntas / estudios sugeridos:** Evaluar signos de irritación peritoneal, hernias en región inguinal/umbilical/incisional y estado de hidratación; considerar **TC de abdomen y pelvis con contraste** (según criterio de Cirugía General y función renal) para localizar punto de transición y descartar signos de isquemia o estrangulación.

#### 4) Borrador de informe generado
> **`[BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y VALIDACIÓN MÉDICA]`**  
> **Estudio:** Radiografía simple de abdomen (bipedestación y decúbito supino) | **ID:** CASO-FICTICIO-002  
> **Indicación clínica:** Femenina de 54 años con dolor cólico, distensión, vómito y ausencia de deposiciones; antecedente de laparotomía.  
> **Técnica:** Proyecciones de abdomen en decúbito supino y bipedestación de adecuada calidad técnica, con visualización de hemidiafragmas.  
> **Comparación:** No se dispone de estudios previos para comparación.  
> **Hallazgos:** Se observa marcada dilatación de múltiples asas de intestino delgado de distribución central, con visualización de válvulas conniventes y presencia de múltiples niveles hidroaéreos en disposición escalonada en la proyección de pie. Se evidencia escaso gas en el marco colónico sin gas identificable en la ampolla rectal. No se observa aire libre subdiafragmático evidente. No se identifican calcificaciones patológicas ni cuerpos extraños radiopacos. Estructuras óseas visibles sin alteraciones agudas evidentes.  
> **Impresión diagnóstica:**  
> 1. Hallazgos altamente sugestivos de obstrucción mecánica de intestino delgado.  
> 2. Sin signos radiográficos evidentes de neumoperitoneo en el estudio actual.  
> **Recomendaciones:** Valoración prioritaria por Cirugía General y correlación con examen físico abdominal. Considerar tomografía computarizada de abdomen según criterio clínico para identificar sitio de transición y descartar complicaciones.

---

### Caso de Ejemplo Ficticio 3: RX de muñeca derecha — Fractura distal de radio

#### 1) Entrada al módulo
- **Descripción de la imagen (ficticia):** RX de muñeca derecha en proyecciones AP y lateral (formato PNG exportado — el sistema muestra nota de entrada no DICOM). Se aprecia trazo de fractura transverso a nivel de la metáfisis distal del radio (aproximadamente a 2 cm de la superficie articular) con angulación y desplazamiento dorsal del fragmento distal, acortamiento radial leve y aparente integridad del trazo articular principal. Aumento de volumen en tejidos blandos dorsales de la muñeca. Huesos del carpo con alineación conservada; apófisis estiloides cubital sin trazo desplazado evidente.
- **Datos clínicos ingresados:**
  - Paciente femenina de 68 años.
  - Motivo / sospecha clínica: caída desde su propia altura con apoyo en mano derecha extendida hace 2 horas; dolor intenso, edema y deformidad visible en muñeca derecha; sospecha de fractura de muñeca.
  - Antecedentes: osteopenia referida en controles previos.

#### 2) Salida de interpretación
- **Calidad técnica:** Aceptable en ambas proyecciones (AP y lateral); *advertencia:* archivo importado en formato PNG (sin metadatos DICOM).
- **Checklist sistemático (ABCS):**
  - *Alineación:* pérdida de la inclinación palmar normal del radio distal con angulación dorsal.
  - *Huesos:* trazo de fractura metafisario distal del radio con desplazamiento dorsal y leve impactación; resto de huesos del carpo y cúbito sin trazos evidentes.
  - *Espacios articulares:* congruencia radiocarpiana y mediocarpiana aparentemente conservada, aunque se sugiere valoración cuidadosa de extensión intraarticular.
  - *Tejidos blandos:* edema dorsal en región distal del antebrazo/muñeca; sin gas ni cuerpos extraños.
- **Hallazgos sospechosos:**
  - Fractura metafisaria distal del radio derecho con desplazamiento y angulación dorsal *(confianza: alta)*.
  - Posible compromiso sutil de la estiloides cubital o extensión intraarticular no completamente descartable en formato PNG *(confianza: baja — requiere verificación directa)*.
- **Banderas de urgencia:** **`[ALERTA DE TRAUMA AGUDO]`** Fractura desplazada de radio distal; verificar de inmediato estado neurovascular distal (pulso radial, llenado capilar, sensibilidad de nervio mediano) y descartar lesión abierta.

#### 3) Correlato clínico
- **Coherencia con la sospecha:** **Concordante.** Mecanismo clásico de caída con mano en extensión (*FOOSH*) en paciente de 68 años con antecedente de osteopenia, plenamente compatible con fractura distal de radio con desplazamiento dorsal (patrón tipo Colles).
- **Diferenciales ordenados:**
  1. Fractura metafisaria distal de radio con desplazamiento dorsal (tipo Colles) (primera posibilidad).
  2. Fractura distal de radio con extensión intraarticular oculta (a confirmar con revisión de alta resolución o proyección oblicua/TC si se plantea cirugía).
  3. Lesión ligamentaria carpiana asociada o fractura no desplazada de estiloides cubital / escafoides (a descartar clínicamente).
- **Preguntas / estudios sugeridos:** Documentar examen neurovascular distal y descartar compromiso del nervio mediano; valorar inmovilización temporal y remisión a Ortopedia; solicitar radiografías de control posreducción si se realiza manejo cerrado.

#### 4) Borrador de informe generado
> **`[BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y VALIDACIÓN MÉDICA]`**  
> **Estudio:** Radiografía de muñeca derecha (proyecciones AP y lateral) | **ID:** CASO-FICTICIO-003  
> **Indicación clínica:** Femenina de 68 años con trauma por caída con apoyo en mano extendida, dolor y deformidad en muñeca derecha.  
> **Técnica:** Proyecciones anteroposterior y lateral de muñeca derecha (imagen importada en formato PNG; limitada en metadatos DICOM).  
> **Comparación:** No se dispone de estudios previos para comparación.  
> **Hallazgos:** Se observa solución de continuidad cortical transversa a nivel de la metáfisis distal del radio derecho, con desplazamiento y angulación dorsal del fragmento distal y discreto acortamiento radial. No se identifica con certeza extensión intraarticular grosera en las imágenes evaluadas, aunque debe corroborarse mediante lectura directa. Alineación general de los huesos del carpo conservada. No se aprecian trazos de fractura desplazados en la ulna distal ni en los huesos del carpo visibles. Aumento de volumen de tejidos blandos en el dorso de la muñeca, sin presencia de gas ni cuerpos extraños radiopacos.  
> **Impresión diagnóstica:**  
> 1. Fractura metafisaria distal del radio derecho con desplazamiento y angulación dorsal (patrón compatible con fractura tipo Colles).  
> 2. Edema de tejidos blandos asociado.  
> **Recomendaciones:** Verificar estado neurovascular distal y correlación con valoración por Ortopedia para definir manejo (reducción cerrada vs. quirúrgico) y control radiográfico posterior.

---

## 9. Criterios de aceptación del MVP y fases posteriores

### 9.1 Criterios de aceptación (¿Cuándo se considera terminado el MVP?)

| Categoría | Criterios verificables de aceptación |
| :--- | :--- |
| **Funcionales (Imágenes y lectura)** | - Acepta DICOM (`.dcm`) y `JPG/PNG` con validación de calidad y soporte de múltiples proyecciones por estudio.<br>- Cubre las 3 modalidades core: RX de tórax, RX de abdomen simple y RX ósea/extremidades básica.<br>- Entrega los 3 niveles de salida (checklist estructurado, hallazgos sospechosos con confianza cualitativa y banderas de urgencia). |
| **Correlato clínico e informes** | - Incorpora datos clínicos mínimos para evaluar coherencia/discrepancia y emitir diferenciales ordenados.<br>- Genera borradores con estructura estándar y plantillas editables por tipo de estudio en español (Colombia).<br>- Muestra de forma persistente la etiqueta de *"Borrador generado por IA"* hasta la firma explícita del profesional. |
| **Seguridad, privacidad y auditoría** | - Opera 100 % *offline* (prueba verificada sin conexión de red saliente).<br>- Incluye anonimización de etiquetas DICOM y respuesta controlada de *"No concluyente"* ante imágenes deficientes.<br>- Dispara alerta destacada con confirmación de lectura ante banderas de urgencia.<br>- Registra auditoría local completa (usuario, versión de modelo, borrador original vs. informe firmado). |
| **Integración local** | - Expone API local documentada (REST o gRPC) con contrato JSON estable y exportación a PDF/DOCX/TXT/JSON.<br>- Se conecta exitosamente con un servidor DICOM local de prueba (p. ej., Orthanc) y/o carpeta vigilada.<br>- Permite el consumo de su JSON estructurado por al menos otro módulo local (Medicina Interna o Cirugía General). |
| **Validación piloto (Metas a validar)** | - Completar un piloto controlado con médicos/radiólogos sobre un conjunto de casos de prueba para validar: concordancia clínica en hallazgos principales, detección de banderas rojas críticas, aceptabilidad de la redacción de borradores y latencia aceptable en el hardware objetivo. *(Métricas cuantitativas específicas a definir y medir durante el piloto).* |

### 9.2 Posibles fases posteriores (Hoja de ruta)
- **Fase 2 (Expansión funcional e interoperabilidad clínica):**
  - Incorporación controlada de **ecografía básica dirigida** (evaluando soporte de secuencias cortas/*cine-loops*).
  - Comparación estructurada con estudios previos del mismo paciente almacenados en el servidor DICOM local.
  - Exportación en formato **DICOM Structured Report (SR)** y conectores **HL7 / FHIR** hacia historias clínicas electrónicas locales.
  - Personalización de plantillas y estilo de redacción por especialista.
- **Fase 3 (Modalidades avanzadas y gestión institucional):**
  - Apoyo inicial en estudios de **TC de urgencias** (p. ej., cráneo simple o tórax/abdomen en hardware institucional con GPU dedicada).
  - Panel local de calidad para jefaturas médicas (estadísticas agregadas y anonimizadas de edición de borradores, tiempos de respuesta y concordancia interna).
  - Soporte multi-estación en red clínica local con cola de priorización automática basada en banderas de urgencia.
