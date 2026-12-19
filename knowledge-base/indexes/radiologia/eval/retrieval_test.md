# Reporte de Pruebas de Recuperación RAG — Módulo de Radiología (MedLocal)

**Fecha de ejecución:** 2026-12-19 | **Motor:** SQLite FTS5 (BM25, `unicode61 remove_diacritics 2`) | **Índice:** `radiologia_rag.sqlite`

> Nota: En SQLite FTS5, `bm25()` devuelve valores negativos donde **un valor más negativo indica mayor relevancia**.

**Resultado global Top-1 por modalidad/región esperada:** **15/15** consultas exitosas.

## Resumen de consultas evaluadas

| # | Consulta en español | Modalidad esperada | Top-1 recuperado (`chunk_id`) | Sección Top-1 | Score BM25 | Coincidencia esperada |
| :-: | :--- | :---: | :--- | :--- | :---: | :---: |
| 1 | `neumotórax a tensión` | `RX/torax` | `rad-rx-torax-02__c006` | 6. Neumotórax y neumotórax a tensión (Bandera Roja Crítica) | `-3.4689` | **OK** |
| 2 | `niveles hidroaéreos obstrucción intestino delgado` | `RX/abdomen` | `rad-rx-abdomen-01__c002` | 2. Obstrucción de intestino delgado (OID) vs. obstrucción colónica | `-13.2694` | **OK** |
| 3 | `hemorragia epidural TC cráneo` | `TC/craneo` | `rad-tc-craneo-01__c001` | 1. Lectura sistemática de la TC de cráneo simple en urgencias | `-9.2559` | **OK** |
| 4 | `nódulo pulmonar seguimiento` | `TC/torax` | `rad-tc-torax-01__c002` | 2. Seguimiento de nódulos pulmonares incidentales (resumen conceptual de criterios Fleischner 2017) | `-8.9832` | **OK** |
| 5 | `posición tubo endotraqueal` | `RX/torax` | `rad-rx-torax-03__c001` | 1. Evaluación sistemática de tubos, catéteres y dispositivos de soporte | `-9.1437` | **OK** |
| 6 | `fractura Salter-Harris` | `RX/musculoesqueletico` | `rad-rx-osea-01__c004` | 4. Fracturas pediátricas y clasificación de Salter-Harris | `-11.2265` | **OK** |
| 7 | `apendicitis TC` | `TC/abdomen_pelvis` | `rad-tc-abdomen-01__c001` | 1. Apendicitis aguda en TC | `-3.4561` | **OK** |
| 8 | `estructura informe radiológico` | `GENERAL/general` | `rad-informes-01__c003` | 3. Comunicación de hallazgos críticos y registro | `-5.4653` | **OK** |
| 9 | `signo de Chilaiditi neumoperitoneo` | `RX/abdomen` | `rad-rx-abdomen-01__c005` | 4. Neumoperitoneo y signos en decúbito supino (Bandera Roja Crítica) | `-6.0389` | **OK** |
| 10 | `derrame pleural signo del menisco` | `RX/torax` | `rad-rx-torax-02__c005` | 5. Derrame pleural | `-8.6006` | **OK** |
| 11 | `MONOCHROME1 VOI LUT ventana nivel DICOM` | `GENERAL/general` | `rad-calidad-dicom-12__c002` | 2. Visualización DICOM frente a imágenes JPG/PNG de 8 bits | `-24.2377` | **OK** |
| 12 | `pliegues cutáneos artefactos neumotórax portátil` | `GENERAL/general` | `rad-calidad-dicom-12__c001` | 1. Artefactos frecuentes que simulan patología o degradan la lectura | `-14.8875` | **OK** |
| 13 | `disnea aguda RX tórax falsos negativos TEP` | `GENERAL/general` | `rad-correlato-motivo-13__c002` | 2. Motivos de estudio frecuentes en RX de tórax | `-12.1124` | **OK** |
| 14 | `flujo validación firma enmienda borrador IA` | `GENERAL/general` | `rad-descripcion-validacion-14__c003` | 3. Flujo Human-in-the-Loop: edición, validación, enmiendas y auditoría | `-27.9861` | **OK** |
| 15 | `descripción hallazgos localización morfología informe` | `GENERAL/general` | `rad-descripcion-validacion-14__c001` | 1. Cómo describir un hallazgo observado en el visor para generar un informe útil | `-11.9658` | **OK** |

## Detalle Top-3 por consulta

### 1. Consulta: `neumotórax a tensión` (esperado: `RX` / `torax`)

1. **`rad-rx-torax-02__c006`** — *6. Neumotórax y neumotórax a tensión (Bandera Roja Crítica)* (`RX` / `torax`, BM25=`-3.4689`, fuentes: `SRC-FLEISCHNER-GLOSS-2024, SRC-IDKD-CHEST-2025, SRC-SP-LUNG-2026, SRC-SP-PTX-2025, SRC-SP-PLEFF-2024, SRC-BTS-PLEURA-2023`)
   > El neumotórax es la presencia de aire en el espacio pleural con colapso secundario del parénquima pulmonar.  - **Hallazgos en bipedestación (PA/AP):** visualización de una **línea pleural visceral fina y blanca** paralel...

2. **`rad-correlato-01__c004`** — *4. Banderas Rojas (*Critical Findings*) que exigen comunicación urgente* (`GENERAL` / `general`, BM25=`-3.0008`, fuentes: `SRC-ACR-COMM-2025, SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-ABDOMEN-2025, SRC-SP-AMI-2023, SRC-SP-ICH-2026`)
   > Alineado con los principios del *ACR Practice Parameter for Communication of Diagnostic Imaging Findings* y la especificación MVP de MedLocal, los siguientes hallazgos deben activar una **alerta visual prioritaria** con...

3. **`rad-informes-01__c003`** — *3. Comunicación de hallazgos críticos y registro* (`GENERAL` / `general`, BM25=`-2.8596`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > Siguiendo los principios de comunicación no rutinaria de hallazgos críticos (ACR): - Ante cualquier **Bandera Roja Crítica** (p. ej., neumotórax a tensión, neumoperitoneo, mala posición crítica de TET/SNG, hemorragia int...

### 2. Consulta: `niveles hidroaéreos obstrucción intestino delgado` (esperado: `RX` / `abdomen`)

1. **`rad-rx-abdomen-01__c002`** — *2. Obstrucción de intestino delgado (OID) vs. obstrucción colónica* (`RX` / `abdomen`, BM25=`-13.2694`, fuentes: `SRC-SP-SBO-2025, SRC-SP-ILEUS-2023, SRC-SP-VOLV-2023, SRC-SP-RIGLER-2022, SRC-SP-CHIL-2023, SRC-SP-ABDOMEN-2025`)
   > - **Intestino delgado (ID):** localización predominantemente **central**, calibre normal **< 3 cm**, presencia de **válvulas conniventes** (*plicae circulares*) que son pliegues finos, cercanos entre sí y que **cruzan co...

2. **`rad-informes-01__c006`** — *Ejemplo 3 (Ficticio) — RX de abdomen simple ANORMAL (Obstrucción de intestino delgado)* (`GENERAL` / `general`, BM25=`-13.2405`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > > **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA**   > **Estudio:** Radiografía de abdomen simple (decúbito supino y bipedestación).   > **Indicación clínica:** Femenina de 58 años con antecedente de a...

3. **`rad-correlato-motivo-13__c003`** — *3. Motivos de estudio frecuentes en RX de abdomen simple* (`GENERAL` / `general`, BM25=`-13.2371`, fuentes: `SRC-IDKD-CHEST-2025, SRC-MINSALUD-NAC-2021, SRC-SP-ABDOMEN-2025, SRC-SP-SALTER-2023`)
   > - **Distensión abdominal, vómito y ausencia de canalización de gases (sospecha de obstrucción):**   - *Hallazgos a buscar:* asas de intestino delgado dilatadas (>3 cm, válvulas conniventes completas), niveles hidroaéreos...

### 3. Consulta: `hemorragia epidural TC cráneo` (esperado: `TC` / `craneo`)

1. **`rad-tc-craneo-01__c001`** — *1. Lectura sistemática de la TC de cráneo simple en urgencias* (`TC` / `craneo`, BM25=`-9.2559`, fuentes: `SRC-SP-ICH-2026, SRC-IDKD-STROKE-2020, SRC-ACR-COMM-2025`)
   > La TC de cráneo sin contraste es la modalidad de primera línea en urgencias para descartar rápidamente hemorragia intracraneal aguda, efecto de masa y fracturas. Debe evaluarse siempre en al menos tres ventanas: **parénq...

2. **`rad-tc-craneo-01__c004`** — *4. Efecto de masa, herniación y trauma craneoencefálico* (`TC` / `craneo`, BM25=`-8.7229`, fuentes: `SRC-SP-ICH-2026, SRC-IDKD-STROKE-2020, SRC-ACR-COMM-2025`)
   > - **Signos críticos de herniación (comunicación inmediata a neurocirugía):** desviación significativa de la línea media (usualmente > 5 mm se asocia a mayor riesgo), borramiento de cisternas basales/perimesencefálicas, h...

3. **`rad-tc-craneo-01__c003`** — *3. ACV isquémico agudo temprano y escala ASPECTS* (`TC` / `craneo`, BM25=`-7.1477`, fuentes: `SRC-SP-ICH-2026, SRC-IDKD-STROKE-2020, SRC-ACR-COMM-2025`)
   > El objetivo prioritario de la TC simple en el código ACV es **excluir hemorragia intracraneal** y cuantificar signos tempranos de isquemia en el territorio de la arteria cerebral media (ACM):  - **Signos tempranos de inf...

### 4. Consulta: `nódulo pulmonar seguimiento` (esperado: `TC` / `torax`)

1. **`rad-tc-torax-01__c002`** — *2. Seguimiento de nódulos pulmonares incidentales (resumen conceptual de criterios Fleischner 2017)* (`TC` / `torax`, BM25=`-8.9832`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-FLEISCHNER-NOD-2017, SRC-FLEISCHNER-GLOSS-2024`)
   > Los criterios de la Sociedad Fleischner (2017) aplican exclusivamente a **nódulos pulmonares incidentales en adultos ≥ 35 años inmunocompetentes sin antecedente de neoplasia maligna conocida** (no aplican a programas de...

2. **`rad-tc-torax-01__c003`** — *3. Patrones principales en TC de tórax (terminología Fleischner 2024)* (`TC` / `torax`, BM25=`-5.1099`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-FLEISCHNER-NOD-2017, SRC-FLEISCHNER-GLOSS-2024`)
   > - **Consolidación:** aumento homogéneo de atenuación parenquimatosa que oscurece los márgenes vasculares y bronquiales; frecuente broncograma aéreo. - **Atenuación en vidrio esmerilado (*ground-glass*):** aumento brumoso...

3. **`rad-tc-torax-01__c001`** — *1. AngioTC pulmonar (CTPA) en sospecha de tromboembolismo pulmonar (TEP)* (`TC` / `torax`, BM25=`-4.6123`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-FLEISCHNER-NOD-2017, SRC-FLEISCHNER-GLOSS-2024`)
   > La **angioTC de arterias pulmonares (CTPA)** es el estándar de referencia en urgencias para confirmar o excluir TEP agudo, con alta sensibilidad (reportada 85–100 %), especificidad (89–98 %) y valor predictivo negativo (...

### 5. Consulta: `posición tubo endotraqueal` (esperado: `RX` / `torax`)

1. **`rad-rx-torax-03__c001`** — *1. Evaluación sistemática de tubos, catéteres y dispositivos de soporte* (`RX` / `torax`, BM25=`-9.1437`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-CONTUS-2024, SRC-SP-PLEFF-2024, SRC-MINSALUD-NAC-2021`)
   > La verificación de dispositivos invasivos en RX de tórax (frecuentemente portátil AP) es una prioridad absoluta por el riesgo inmediato de complicaciones potencialmente mortales si están mal posicionados.  ### Tubo endot...

2. **`rad-rx-torax-03__c002`** — *Tubo de toracostomía (tubo a tórax) y otros dispositivos* (`RX` / `torax`, BM25=`-8.4804`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-CONTUS-2024, SRC-SP-PLEFF-2024, SRC-MINSALUD-NAC-2021`)
   > - **Tubo a tórax:** verificar que **todos los orificios de drenaje** (incluido el orificio proximal marcado por una interrupción en la banda radiopaca del tubo) se encuentren **dentro de la cavidad pleural** y no en los...

3. **`rad-rx-torax-01__c002`** — *2. Método de lectura sistemática (9 compartimentos y esquema ABCDEF)* (`RX` / `torax`, BM25=`-8.1931`, fuentes: `SRC-IDKD-CHEST-2025, SRC-SP-LUNG-2026, SRC-MINSALUD-NAC-2021`)
   > Para reducir la omisión de hallazgos secundarios (*satisfacción de búsqueda*), se recomienda una revisión estructurada por compartimentos anatómicos, combinando el enfoque de nueve compartimentos descrito en la literatur...

### 6. Consulta: `fractura Salter-Harris` (esperado: `RX` / `musculoesqueletico`)

1. **`rad-rx-osea-01__c004`** — *4. Fracturas pediátricas y clasificación de Salter-Harris* (`RX` / `musculoesqueletico`, BM25=`-11.2265`, fuentes: `SRC-SP-SALTER-2023, SRC-SP-VERT-2023`)
   > El hueso pediátrico es más flexible, posee periostio grueso y presenta placas de crecimiento (**fisis**), lo que produce patrones específicos:  ### Clasificación de Salter-Harris (compromiso fisario — mnemotecnia SALTER)...

2. **`rad-correlato-motivo-13__c004`** — *4. Motivos de estudio frecuentes en RX ósea básica* (`GENERAL` / `general`, BM25=`-10.9661`, fuentes: `SRC-IDKD-CHEST-2025, SRC-MINSALUD-NAC-2021, SRC-SP-ABDOMEN-2025, SRC-SP-SALTER-2023`)
   > - **Trauma agudo de extremidad / impotencia funcional:**   - *Hallazgos a buscar:* trazo de fractura en al menos dos proyecciones ortogonales, pérdida de congruencia articular (luxación/subluxación), signos indirectos (s...

3. **`rad-rx-osea-01__c001`** — *1. Descripción sistemática de fracturas (estándar ortopédico-radiológico)* (`RX` / `musculoesqueletico`, BM25=`-5.9353`, fuentes: `SRC-SP-SALTER-2023, SRC-SP-VERT-2023`)
   > Para que el informe sea útil para urgencias y ortopedia, toda fractura debe describirse de forma ordenada: 1. **Hueso y lateralidad:** hueso afectado, lado derecho/izquierdo y segmento anatómico (**epífisis, fisis, metáf...

### 7. Consulta: `apendicitis TC` (esperado: `TC` / `abdomen_pelvis`)

1. **`rad-tc-abdomen-01__c001`** — *1. Apendicitis aguda en TC* (`TC` / `abdomen_pelvis`, BM25=`-3.4561`, fuentes: `SRC-SP-APPEND-2026, SRC-SP-DIVERT-2023, SRC-SP-AMI-2023, SRC-SP-ABDOMEN-2025, SRC-SP-PANCR-2025, SRC-SP-CHOLEC-2025, SRC-SP-UROLITH-2024, SRC-SP-SBO-2025, SRC-SP-VOLV-2023`)
   > La **TC de abdomen y pelvis con contraste intravenoso** (generalmente sin necesidad de contraste oral ni rectal) es la modalidad de elección en adultos no gestantes con sospecha de apendicitis aguda.  - **Criterios diagn...

2. **`rad-rx-abdomen-01__c004`** — *3. Íleo paralítico (adinámico) vs. obstrucción mecánica* (`RX` / `abdomen`, BM25=`-2.7329`, fuentes: `SRC-SP-SBO-2025, SRC-SP-ILEUS-2023, SRC-SP-VOLV-2023, SRC-SP-RIGLER-2022, SRC-SP-CHIL-2023, SRC-SP-ABDOMEN-2025`)
   > Diferenciar íleo funcional de obstrucción mecánica en RX simple es frecuentemente desafiante, especialmente frente a obstrucciones parciales:  - **Íleo paralítico generalizado:** dilatación **proporcionada y difusa** tan...

3. **`rad-correlato-motivo-13__c003`** — *3. Motivos de estudio frecuentes en RX de abdomen simple* (`GENERAL` / `general`, BM25=`-2.73`, fuentes: `SRC-IDKD-CHEST-2025, SRC-MINSALUD-NAC-2021, SRC-SP-ABDOMEN-2025, SRC-SP-SALTER-2023`)
   > - **Distensión abdominal, vómito y ausencia de canalización de gases (sospecha de obstrucción):**   - *Hallazgos a buscar:* asas de intestino delgado dilatadas (>3 cm, válvulas conniventes completas), niveles hidroaéreos...

### 8. Consulta: `estructura informe radiológico` (esperado: `GENERAL` / `general`)

1. **`rad-informes-01__c003`** — *3. Comunicación de hallazgos críticos y registro* (`GENERAL` / `general`, BM25=`-5.4653`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > Siguiendo los principios de comunicación no rutinaria de hallazgos críticos (ACR): - Ante cualquier **Bandera Roja Crítica** (p. ej., neumotórax a tensión, neumoperitoneo, mala posición crítica de TET/SNG, hemorragia int...

2. **`rad-informes-01__c001`** — *1. Estándares de informe estructurado y secciones obligatorias* (`GENERAL` / `general`, BM25=`-4.6773`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > Los informes estructurados por secciones estandarizadas mejoran la legibilidad para el médico tratante, reducen omisiones accidentales, minimizan ambigüedades y facilitan la auditoría clínica y la futura interoperabilida...

3. **`rad-informes-01__c004`** — *4. Checklist anti-omisión antes de finalizar el borrador* (`GENERAL` / `general`, BM25=`-4.4229`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > Antes de emitir el borrador estructurado, el módulo verifica internamente: - [ ] ¿Se registró la proyección, calidad técnica y limitaciones (especialmente si es AP portátil o imagen PNG/JPG no DICOM)? - [ ] ¿Se evaluaron...

### 9. Consulta: `signo de Chilaiditi neumoperitoneo` (esperado: `RX` / `abdomen`)

1. **`rad-rx-abdomen-01__c005`** — *4. Neumoperitoneo y signos en decúbito supino (Bandera Roja Crítica)* (`RX` / `abdomen`, BM25=`-6.0389`, fuentes: `SRC-SP-SBO-2025, SRC-SP-ILEUS-2023, SRC-SP-VOLV-2023, SRC-SP-RIGLER-2022, SRC-SP-CHIL-2023, SRC-SP-ABDOMEN-2025`)
   > La presencia de **aire libre intraperitoneal** en un paciente sin cirugía abdominal reciente (usualmente primeros 5–10 días post-laparotomía/laparoscopia) ni diálisis peritoneal es una **emergencia quirúrgica** por perfo...

2. **`rad-correlato-01__c003`** — *3. Diagnósticos diferenciales rápidos por patrón radiológico* (`GENERAL` / `general`, BM25=`-5.2866`, fuentes: `SRC-ACR-COMM-2025, SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-ABDOMEN-2025, SRC-SP-AMI-2023, SRC-SP-ICH-2026`)
   > | Patrón en imagen | Diferenciales principales a priorizar según clínica | | :--- | :--- | | **Consolidación alveolar focal** | Neumonía bacteriana, atelectasia segmentaria, infarto pulmonar, contusión pulmonar (trauma),...

3. **`rad-correlato-01__c002`** — *2. Mapeo práctico: motivo de consulta → hallazgos esperados, alternativos y paso sugerido* (`GENERAL` / `general`, BM25=`-4.6282`, fuentes: `SRC-ACR-COMM-2025, SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-ABDOMEN-2025, SRC-SP-AMI-2023, SRC-SP-ICH-2026`)
   > - **Hallazgos esperados en RX tórax:** consolidación lobar o multifocal con o sin broncograma aéreo; eventual derrame paraneumónico. - **Hallazgos alternativos importantes:** edema pulmonar cardiogénico, atelectasia obst...

### 10. Consulta: `derrame pleural signo del menisco` (esperado: `RX` / `torax`)

1. **`rad-rx-torax-02__c005`** — *5. Derrame pleural* (`RX` / `torax`, BM25=`-8.6006`, fuentes: `SRC-FLEISCHNER-GLOSS-2024, SRC-IDKD-CHEST-2025, SRC-SP-LUNG-2026, SRC-SP-PTX-2025, SRC-SP-PLEFF-2024, SRC-BTS-PLEURA-2023`)
   > - **Hallazgos clásicos en bipedestación:** borramiento del ángulo costofrénico con contorno superior cóncavo ascendente hacia la pared torácica lateral (**signo del menisco**). Los derrames pequeños se detectan primero e...

2. **`rad-informes-01__c005`** — *5. Ejemplos de referencia de informes (normales y anormales — casos ficticios)* (`GENERAL` / `general`, BM25=`-1.851`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > > **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA**   > **Estudio:** Radiografía de tórax (proyecciones PA y lateral).   > **Indicación clínica:** Control preoperatorio / tos seca leve de 5 días, sin fi...

3. **`rad-correlato-motivo-13__c002`** — *2. Motivos de estudio frecuentes en RX de tórax* (`GENERAL` / `general`, BM25=`-1.8137`, fuentes: `SRC-IDKD-CHEST-2025, SRC-MINSALUD-NAC-2021, SRC-SP-ABDOMEN-2025, SRC-SP-SALTER-2023`)
   > - **Disnea aguda / hipoxemia:**   - *Hallazgos a buscar dirigidamente:* edema pulmonar agudo (congestión perihiliar, líneas B de Kerley, derrame pleural bilateral, cardiomegalia en PA), neumotórax, derrame pleural masivo...

### 11. Consulta: `MONOCHROME1 VOI LUT ventana nivel DICOM` (esperado: `GENERAL` / `general`)

1. **`rad-calidad-dicom-12__c002`** — *2. Visualización DICOM frente a imágenes JPG/PNG de 8 bits* (`GENERAL` / `general`, BM25=`-24.2377`, fuentes: `SRC-DICOM-PS33-2025, SRC-IDKD-CHEST-2025, SRC-ACR-COMM-2025`)
   > - **Rango dinámico (`BitsStored`):** los archivos DICOM diagnósticos almacenan habitualmente **10, 12 o 16 bits** por píxel (1 024 a 65 536 tonos de gris), mientras que JPG y PNG estándar solo almacenan **8 bits** (256 t...

2. **`rad-calidad-dicom-12__c003`** — *3. Uso clínico de presets de ventana e inversión en radiografía y TC* (`GENERAL` / `general`, BM25=`-14.756`, fuentes: `SRC-DICOM-PS33-2025, SRC-IDKD-CHEST-2025, SRC-ACR-COMM-2025`)
   > - **RX de tórax:** ventana estándar para revisión global; ventana de parénquima (mayor contraste en tonos oscuros) para infiltrados tenues y líneas de neumotórax; ventana de mediastino/retrocardíaco (nivel más alto) para...

3. **`rad-calidad-dicom-12__c001`** — *1. Artefactos frecuentes que simulan patología o degradan la lectura* (`GENERAL` / `general`, BM25=`-9.9682`, fuentes: `SRC-DICOM-PS33-2025, SRC-IDKD-CHEST-2025, SRC-ACR-COMM-2025`)
   > Reconocer artefactos técnicos antes de formular un diagnóstico diferencial evita falsos positivos y estudios innecesarios:  - **Pliegues cutáneos en RX de tórax portátil:** líneas curvilíneas de densidad blanda que suele...

### 12. Consulta: `pliegues cutáneos artefactos neumotórax portátil` (esperado: `GENERAL` / `general`)

1. **`rad-calidad-dicom-12__c001`** — *1. Artefactos frecuentes que simulan patología o degradan la lectura* (`GENERAL` / `general`, BM25=`-14.8875`, fuentes: `SRC-DICOM-PS33-2025, SRC-IDKD-CHEST-2025, SRC-ACR-COMM-2025`)
   > Reconocer artefactos técnicos antes de formular un diagnóstico diferencial evita falsos positivos y estudios innecesarios:  - **Pliegues cutáneos en RX de tórax portátil:** líneas curvilíneas de densidad blanda que suele...

2. **`rad-rx-torax-01__c001`** — *1. Evaluación previa de calidad técnica y proyecciones* (`RX` / `torax`, BM25=`-12.2432`, fuentes: `SRC-IDKD-CHEST-2025, SRC-SP-LUNG-2026, SRC-MINSALUD-NAC-2021`)
   > Antes de describir cualquier alteración pulmonar o mediastinal, toda lectura preliminar de radiografía (RX) de tórax debe verificar la **calidad técnica** y la **proyección**, ya que un defecto técnico puede simular pato...

3. **`rad-rx-torax-01__c003`** — *3. Zonas ciegas frecuentes y errores de interpretación (*pitfalls*)* (`RX` / `torax`, BM25=`-8.7091`, fuentes: `SRC-IDKD-CHEST-2025, SRC-SP-LUNG-2026, SRC-MINSALUD-NAC-2021`)
   > Una proporción importante de lesiones inadvertidas en RX de tórax —incluidos nódulos pulmonares y neoplasias, que con frecuencia se ubican en los lóbulos superiores, especialmente el lóbulo superior derecho— ocurre en re...

### 13. Consulta: `disnea aguda RX tórax falsos negativos TEP` (esperado: `GENERAL` / `general`)

1. **`rad-correlato-motivo-13__c002`** — *2. Motivos de estudio frecuentes en RX de tórax* (`GENERAL` / `general`, BM25=`-12.1124`, fuentes: `SRC-IDKD-CHEST-2025, SRC-MINSALUD-NAC-2021, SRC-SP-ABDOMEN-2025, SRC-SP-SALTER-2023`)
   > - **Disnea aguda / hipoxemia:**   - *Hallazgos a buscar dirigidamente:* edema pulmonar agudo (congestión perihiliar, líneas B de Kerley, derrame pleural bilateral, cardiomegalia en PA), neumotórax, derrame pleural masivo...

2. **`rad-correlato-01__c002`** — *2. Mapeo práctico: motivo de consulta → hallazgos esperados, alternativos y paso sugerido* (`GENERAL` / `general`, BM25=`-7.8255`, fuentes: `SRC-ACR-COMM-2025, SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-ABDOMEN-2025, SRC-SP-AMI-2023, SRC-SP-ICH-2026`)
   > - **Hallazgos esperados en RX tórax:** consolidación lobar o multifocal con o sin broncograma aéreo; eventual derrame paraneumónico. - **Hallazgos alternativos importantes:** edema pulmonar cardiogénico, atelectasia obst...

3. **`rad-correlato-motivo-13__c001`** — *1. Principio de respuesta directa al motivo de estudio* (`GENERAL` / `general`, BM25=`-6.3703`, fuentes: `SRC-IDKD-CHEST-2025, SRC-MINSALUD-NAC-2021, SRC-SP-ABDOMEN-2025, SRC-SP-SALTER-2023`)
   > Todo borrador radiológico útil debe responder explícitamente la pregunta clínica del médico solicitante: **¿los hallazgos explican el motivo de estudio?**, **¿qué diagnósticos diferenciales son más plausibles?** y **¿qué...

### 14. Consulta: `flujo validación firma enmienda borrador IA` (esperado: `GENERAL` / `general`)

1. **`rad-descripcion-validacion-14__c003`** — *3. Flujo Human-in-the-Loop: edición, validación, enmiendas y auditoría* (`GENERAL` / `general`, BM25=`-27.9861`, fuentes: `SRC-RSNA-RADREPORT, SRC-ESR-SR-2023, SRC-ACR-COMM-2025`)
   > - **Estado inicial (`ai_draft`):** toda salida asistida por IA se presenta con el aviso inmutable `BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA`. El médico debe revisar directamente la imagen en el vis...

2. **`rad-informes-01__c004`** — *4. Checklist anti-omisión antes de finalizar el borrador* (`GENERAL` / `general`, BM25=`-10.8977`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > Antes de emitir el borrador estructurado, el módulo verifica internamente: - [ ] ¿Se registró la proyección, calidad técnica y limitaciones (especialmente si es AP portátil o imagen PNG/JPG no DICOM)? - [ ] ¿Se evaluaron...

3. **`rad-descripcion-validacion-14__c001`** — *1. Cómo describir un hallazgo observado en el visor para generar un informe útil* (`GENERAL` / `general`, BM25=`-10.1147`, fuentes: `SRC-RSNA-RADREPORT, SRC-ESR-SR-2023, SRC-ACR-COMM-2025`)
   > Cuando el médico describe hallazgos en el visor (con o sin apoyo de un clasificador ONNX), una redacción precisa permite que el borrador estructurado y los diagnósticos diferenciales sean clínicamente accionables:  1. **...

### 15. Consulta: `descripción hallazgos localización morfología informe` (esperado: `GENERAL` / `general`)

1. **`rad-descripcion-validacion-14__c001`** — *1. Cómo describir un hallazgo observado en el visor para generar un informe útil* (`GENERAL` / `general`, BM25=`-11.9658`, fuentes: `SRC-RSNA-RADREPORT, SRC-ESR-SR-2023, SRC-ACR-COMM-2025`)
   > Cuando el médico describe hallazgos en el visor (con o sin apoyo de un clasificador ONNX), una redacción precisa permite que el borrador estructurado y los diagnósticos diferenciales sean clínicamente accionables:  1. **...

2. **`rad-rx-abdomen-02__c003`** — *3. Cuerpos extraños abdominales* (`RX` / `abdomen`, BM25=`-6.2585`, fuentes: `SRC-SP-PNEUMAT-2023, SRC-SP-UROLITH-2024, SRC-SP-ABDOMEN-2025`)
   > - **Qué describir:** número, morfología, tamaño aproximado, radiopacidad, localización anatómica probable (esófago distal, estómago, intestino delgado, colon, recto o tejidos blandos) y **presencia o ausencia de signos d...

3. **`rad-descripcion-validacion-14__c002`** — *2. Reglas de redacción para cada sección editable del informe* (`GENERAL` / `general`, BM25=`-6.0096`, fuentes: `SRC-RSNA-RADREPORT, SRC-ESR-SR-2023, SRC-ACR-COMM-2025`)
   > - **Indicación clínica:** breve, clínica y pseudonimizada (edad, sexo, síntoma principal y sospecha diagnóstica). - **Técnica:** modalidad, proyecciones evaluadas, posición del paciente, calidad diagnóstica y limitacione...

