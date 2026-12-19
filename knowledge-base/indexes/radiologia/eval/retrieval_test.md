# Reporte de Pruebas de Recuperación RAG — Módulo de Radiología (MedLocal)

**Fecha de ejecución:** 2026-12-19 | **Motor:** SQLite FTS5 (BM25, `unicode61 remove_diacritics 2`) | **Índice:** `radiologia_rag.sqlite`

> Nota: En SQLite FTS5, `bm25()` devuelve valores negativos donde **un valor más negativo indica mayor relevancia**.

**Resultado global Top-1 por modalidad/región esperada:** **9/10** consultas exitosas.

## Resumen de consultas evaluadas

| # | Consulta en español | Modalidad esperada | Top-1 recuperado (`chunk_id`) | Sección Top-1 | Score BM25 | Coincidencia esperada |
| :-: | :--- | :---: | :--- | :--- | :---: | :---: |
| 1 | `neumotórax a tensión` | `RX/torax` | `rad-rx-torax-02__c006` | 6. Neumotórax y neumotórax a tensión (Bandera Roja Crítica) | `-3.01` | **OK** |
| 2 | `niveles hidroaéreos obstrucción intestino delgado` | `RX/abdomen` | `rad-informes-01__c006` | Ejemplo 3 (Ficticio) — RX de abdomen simple ANORMAL (Obstrucción de intestino delgado) | `-12.8252` | **REVISAR** |
| 3 | `hemorragia epidural TC cráneo` | `TC/craneo` | `rad-tc-craneo-01__c001` | 1. Lectura sistemática de la TC de cráneo simple en urgencias | `-8.3739` | **OK** |
| 4 | `nódulo pulmonar seguimiento` | `TC/torax` | `rad-tc-torax-01__c002` | 2. Seguimiento de nódulos pulmonares incidentales (resumen conceptual de criterios Fleischner 2017) | `-8.0342` | **OK** |
| 5 | `posición tubo endotraqueal` | `RX/torax` | `rad-rx-torax-03__c001` | 1. Evaluación sistemática de tubos, catéteres y dispositivos de soporte | `-9.4223` | **OK** |
| 6 | `fractura Salter-Harris` | `RX/musculoesqueletico` | `rad-rx-osea-01__c004` | 4. Fracturas pediátricas y clasificación de Salter-Harris | `-11.2556` | **OK** |
| 7 | `apendicitis TC` | `TC/abdomen_pelvis` | `rad-tc-abdomen-01__c001` | 1. Apendicitis aguda en TC | `-3.3063` | **OK** |
| 8 | `estructura informe radiológico` | `GENERAL/general` | `rad-informes-01__c003` | 3. Comunicación de hallazgos críticos y registro | `-5.6021` | **OK** |
| 9 | `signo de Chilaiditi neumoperitoneo` | `RX/abdomen` | `rad-rx-abdomen-01__c005` | 4. Neumoperitoneo y signos en decúbito supino (Bandera Roja Crítica) | `-5.4069` | **OK** |
| 10 | `derrame pleural signo del menisco` | `RX/torax` | `rad-rx-torax-02__c005` | 5. Derrame pleural | `-8.0468` | **OK** |

## Detalle Top-3 por consulta

### 1. Consulta: `neumotórax a tensión` (esperado: `RX` / `torax`)

1. **`rad-rx-torax-02__c006`** — *6. Neumotórax y neumotórax a tensión (Bandera Roja Crítica)* (`RX` / `torax`, BM25=`-3.01`, fuentes: `SRC-FLEISCHNER-GLOSS-2024, SRC-IDKD-CHEST-2025, SRC-SP-LUNG-2026, SRC-SP-PTX-2025, SRC-SP-PLEFF-2024, SRC-BTS-PLEURA-2023`)
   > El neumotórax es la presencia de aire en el espacio pleural con colapso secundario del parénquima pulmonar.  - **Hallazgos en bipedestación (PA/AP):** visualización de una **línea pleural visceral fina y blanca** paralel...

2. **`rad-correlato-01__c004`** — *4. Banderas Rojas (*Critical Findings*) que exigen comunicación urgente* (`GENERAL` / `general`, BM25=`-2.6173`, fuentes: `SRC-ACR-COMM-2025, SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-ABDOMEN-2025, SRC-SP-AMI-2023, SRC-SP-ICH-2026`)
   > Alineado con los principios del *ACR Practice Parameter for Communication of Diagnostic Imaging Findings* y la especificación MVP de MedLocal, los siguientes hallazgos deben activar una **alerta visual prioritaria** con...

3. **`rad-informes-01__c003`** — *3. Comunicación de hallazgos críticos y registro* (`GENERAL` / `general`, BM25=`-2.4852`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > Siguiendo los principios de comunicación no rutinaria de hallazgos críticos (ACR): - Ante cualquier **Bandera Roja Crítica** (p. ej., neumotórax a tensión, neumoperitoneo, mala posición crítica de TET/SNG, hemorragia int...

### 2. Consulta: `niveles hidroaéreos obstrucción intestino delgado` (esperado: `RX` / `abdomen`)

1. **`rad-informes-01__c006`** — *Ejemplo 3 (Ficticio) — RX de abdomen simple ANORMAL (Obstrucción de intestino delgado)* (`GENERAL` / `general`, BM25=`-12.8252`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > > **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA**   > **Estudio:** Radiografía de abdomen simple (decúbito supino y bipedestación).   > **Indicación clínica:** Femenina de 58 años con antecedente de a...

2. **`rad-rx-abdomen-01__c002`** — *2. Obstrucción de intestino delgado (OID) vs. obstrucción colónica* (`RX` / `abdomen`, BM25=`-12.8184`, fuentes: `SRC-SP-SBO-2025, SRC-SP-ILEUS-2023, SRC-SP-VOLV-2023, SRC-SP-RIGLER-2022, SRC-SP-CHIL-2023, SRC-SP-ABDOMEN-2025`)
   > - **Intestino delgado (ID):** localización predominantemente **central**, calibre normal **< 3 cm**, presencia de **válvulas conniventes** (*plicae circulares*) que son pliegues finos, cercanos entre sí y que **cruzan co...

3. **`rad-rx-abdomen-01__c001`** — *1. Proyecciones, calidad técnica y lectura sistemática* (`RX` / `abdomen`, BM25=`-12.5954`, fuentes: `SRC-SP-SBO-2025, SRC-SP-ILEUS-2023, SRC-SP-VOLV-2023, SRC-SP-RIGLER-2022, SRC-SP-CHIL-2023, SRC-SP-ABDOMEN-2025`)
   > - **Proyecciones habituales:**   - **Decúbito supino:** evalúa el patrón de distribución del gas intestinal, calibre de asas, contornos de órganos sólidos, líneas del psoas, calcificaciones y cuerpos extraños. Debe inclu...

### 3. Consulta: `hemorragia epidural TC cráneo` (esperado: `TC` / `craneo`)

1. **`rad-tc-craneo-01__c001`** — *1. Lectura sistemática de la TC de cráneo simple en urgencias* (`TC` / `craneo`, BM25=`-8.3739`, fuentes: `SRC-SP-ICH-2026, SRC-IDKD-STROKE-2020, SRC-ACR-COMM-2025`)
   > La TC de cráneo sin contraste es la modalidad de primera línea en urgencias para descartar rápidamente hemorragia intracraneal aguda, efecto de masa y fracturas. Debe evaluarse siempre en al menos tres ventanas: **parénq...

2. **`rad-tc-craneo-01__c004`** — *4. Efecto de masa, herniación y trauma craneoencefálico* (`TC` / `craneo`, BM25=`-7.9183`, fuentes: `SRC-SP-ICH-2026, SRC-IDKD-STROKE-2020, SRC-ACR-COMM-2025`)
   > - **Signos críticos de herniación (comunicación inmediata a neurocirugía):** desviación significativa de la línea media (usualmente > 5 mm se asocia a mayor riesgo), borramiento de cisternas basales/perimesencefálicas, h...

3. **`rad-tc-craneo-01__c003`** — *3. ACV isquémico agudo temprano y escala ASPECTS* (`TC` / `craneo`, BM25=`-6.4322`, fuentes: `SRC-SP-ICH-2026, SRC-IDKD-STROKE-2020, SRC-ACR-COMM-2025`)
   > El objetivo prioritario de la TC simple en el código ACV es **excluir hemorragia intracraneal** y cuantificar signos tempranos de isquemia en el territorio de la arteria cerebral media (ACM):  - **Signos tempranos de inf...

### 4. Consulta: `nódulo pulmonar seguimiento` (esperado: `TC` / `torax`)

1. **`rad-tc-torax-01__c002`** — *2. Seguimiento de nódulos pulmonares incidentales (resumen conceptual de criterios Fleischner 2017)* (`TC` / `torax`, BM25=`-8.0342`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-FLEISCHNER-NOD-2017, SRC-FLEISCHNER-GLOSS-2024`)
   > Los criterios de la Sociedad Fleischner (2017) aplican exclusivamente a **nódulos pulmonares incidentales en adultos ≥ 35 años inmunocompetentes sin antecedente de neoplasia maligna conocida** (no aplican a programas de...

2. **`rad-tc-torax-01__c003`** — *3. Patrones principales en TC de tórax (terminología Fleischner 2024)* (`TC` / `torax`, BM25=`-4.5578`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-FLEISCHNER-NOD-2017, SRC-FLEISCHNER-GLOSS-2024`)
   > - **Consolidación:** aumento homogéneo de atenuación parenquimatosa que oscurece los márgenes vasculares y bronquiales; frecuente broncograma aéreo. - **Atenuación en vidrio esmerilado (*ground-glass*):** aumento brumoso...

3. **`rad-tc-torax-01__c001`** — *1. AngioTC pulmonar (CTPA) en sospecha de tromboembolismo pulmonar (TEP)* (`TC` / `torax`, BM25=`-4.1038`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-FLEISCHNER-NOD-2017, SRC-FLEISCHNER-GLOSS-2024`)
   > La **angioTC de arterias pulmonares (CTPA)** es el estándar de referencia en urgencias para confirmar o excluir TEP agudo, con alta sensibilidad (reportada 85–100 %), especificidad (89–98 %) y valor predictivo negativo (...

### 5. Consulta: `posición tubo endotraqueal` (esperado: `RX` / `torax`)

1. **`rad-rx-torax-03__c001`** — *1. Evaluación sistemática de tubos, catéteres y dispositivos de soporte* (`RX` / `torax`, BM25=`-9.4223`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-CONTUS-2024, SRC-SP-PLEFF-2024, SRC-MINSALUD-NAC-2021`)
   > La verificación de dispositivos invasivos en RX de tórax (frecuentemente portátil AP) es una prioridad absoluta por el riesgo inmediato de complicaciones potencialmente mortales si están mal posicionados.  ### Tubo endot...

2. **`rad-rx-torax-03__c002`** — *Tubo de toracostomía (tubo a tórax) y otros dispositivos* (`RX` / `torax`, BM25=`-8.7352`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-CONTUS-2024, SRC-SP-PLEFF-2024, SRC-MINSALUD-NAC-2021`)
   > - **Tubo a tórax:** verificar que **todos los orificios de drenaje** (incluido el orificio proximal marcado por una interrupción en la banda radiopaca del tubo) se encuentren **dentro de la cavidad pleural** y no en los...

3. **`rad-rx-torax-01__c002`** — *2. Método de lectura sistemática (9 compartimentos y esquema ABCDEF)* (`RX` / `torax`, BM25=`-8.5425`, fuentes: `SRC-IDKD-CHEST-2025, SRC-SP-LUNG-2026, SRC-MINSALUD-NAC-2021`)
   > Para reducir la omisión de hallazgos secundarios (*satisfacción de búsqueda*), se recomienda una revisión estructurada por compartimentos anatómicos, combinando el enfoque de nueve compartimentos descrito en la literatur...

### 6. Consulta: `fractura Salter-Harris` (esperado: `RX` / `musculoesqueletico`)

1. **`rad-rx-osea-01__c004`** — *4. Fracturas pediátricas y clasificación de Salter-Harris* (`RX` / `musculoesqueletico`, BM25=`-11.2556`, fuentes: `SRC-SP-SALTER-2023, SRC-SP-VERT-2023`)
   > El hueso pediátrico es más flexible, posee periostio grueso y presenta placas de crecimiento (**fisis**), lo que produce patrones específicos:  ### Clasificación de Salter-Harris (compromiso fisario — mnemotecnia SALTER)...

2. **`rad-rx-osea-01__c001`** — *1. Descripción sistemática de fracturas (estándar ortopédico-radiológico)* (`RX` / `musculoesqueletico`, BM25=`-6.0105`, fuentes: `SRC-SP-SALTER-2023, SRC-SP-VERT-2023`)
   > Para que el informe sea útil para urgencias y ortopedia, toda fractura debe describirse de forma ordenada: 1. **Hueso y lateralidad:** hueso afectado, lado derecho/izquierdo y segmento anatómico (**epífisis, fisis, metáf...

3. **`rad-rx-osea-01__c002`** — *2. Signos indirectos sutiles y fracturas ocultas* (`RX` / `musculoesqueletico`, BM25=`-5.9913`, fuentes: `SRC-SP-SALTER-2023, SRC-SP-VERT-2023`)
   > Una radiografía inicial sin trazo cortical evidente **no descarta fractura oculta** si existe dolor focal intenso tras trauma: - **Codo (signo de la almohadilla grasa):** en proyección lateral en flexión de 90°, la visib...

### 7. Consulta: `apendicitis TC` (esperado: `TC` / `abdomen_pelvis`)

1. **`rad-tc-abdomen-01__c001`** — *1. Apendicitis aguda en TC* (`TC` / `abdomen_pelvis`, BM25=`-3.3063`, fuentes: `SRC-SP-APPEND-2026, SRC-SP-DIVERT-2023, SRC-SP-AMI-2023, SRC-SP-ABDOMEN-2025, SRC-SP-PANCR-2025, SRC-SP-CHOLEC-2025, SRC-SP-UROLITH-2024, SRC-SP-SBO-2025, SRC-SP-VOLV-2023`)
   > La **TC de abdomen y pelvis con contraste intravenoso** (generalmente sin necesidad de contraste oral ni rectal) es la modalidad de elección en adultos no gestantes con sospecha de apendicitis aguda.  - **Criterios diagn...

2. **`rad-rx-abdomen-01__c004`** — *3. Íleo paralítico (adinámico) vs. obstrucción mecánica* (`RX` / `abdomen`, BM25=`-2.625`, fuentes: `SRC-SP-SBO-2025, SRC-SP-ILEUS-2023, SRC-SP-VOLV-2023, SRC-SP-RIGLER-2022, SRC-SP-CHIL-2023, SRC-SP-ABDOMEN-2025`)
   > Diferenciar íleo funcional de obstrucción mecánica en RX simple es frecuentemente desafiante, especialmente frente a obstrucciones parciales:  - **Íleo paralítico generalizado:** dilatación **proporcionada y difusa** tan...

3. **`rad-correlato-01__c002`** — *2. Mapeo práctico: motivo de consulta → hallazgos esperados, alternativos y paso sugerido* (`GENERAL` / `general`, BM25=`-2.1147`, fuentes: `SRC-ACR-COMM-2025, SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-ABDOMEN-2025, SRC-SP-AMI-2023, SRC-SP-ICH-2026`)
   > - **Hallazgos esperados en RX tórax:** consolidación lobar o multifocal con o sin broncograma aéreo; eventual derrame paraneumónico. - **Hallazgos alternativos importantes:** edema pulmonar cardiogénico, atelectasia obst...

### 8. Consulta: `estructura informe radiológico` (esperado: `GENERAL` / `general`)

1. **`rad-informes-01__c003`** — *3. Comunicación de hallazgos críticos y registro* (`GENERAL` / `general`, BM25=`-5.6021`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > Siguiendo los principios de comunicación no rutinaria de hallazgos críticos (ACR): - Ante cualquier **Bandera Roja Crítica** (p. ej., neumotórax a tensión, neumoperitoneo, mala posición crítica de TET/SNG, hemorragia int...

2. **`rad-informes-01__c001`** — *1. Estándares de informe estructurado y secciones obligatorias* (`GENERAL` / `general`, BM25=`-4.8677`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > Los informes estructurados por secciones estandarizadas mejoran la legibilidad para el médico tratante, reducen omisiones accidentales, minimizan ambigüedades y facilitan la auditoría clínica y la futura interoperabilida...

3. **`rad-informes-01__c004`** — *4. Checklist anti-omisión antes de finalizar el borrador* (`GENERAL` / `general`, BM25=`-4.4566`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > Antes de emitir el borrador estructurado, el módulo verifica internamente: - [ ] ¿Se registró la proyección, calidad técnica y limitaciones (especialmente si es AP portátil o imagen PNG/JPG no DICOM)? - [ ] ¿Se evaluaron...

### 9. Consulta: `signo de Chilaiditi neumoperitoneo` (esperado: `RX` / `abdomen`)

1. **`rad-rx-abdomen-01__c005`** — *4. Neumoperitoneo y signos en decúbito supino (Bandera Roja Crítica)* (`RX` / `abdomen`, BM25=`-5.4069`, fuentes: `SRC-SP-SBO-2025, SRC-SP-ILEUS-2023, SRC-SP-VOLV-2023, SRC-SP-RIGLER-2022, SRC-SP-CHIL-2023, SRC-SP-ABDOMEN-2025`)
   > La presencia de **aire libre intraperitoneal** en un paciente sin cirugía abdominal reciente (usualmente primeros 5–10 días post-laparotomía/laparoscopia) ni diálisis peritoneal es una **emergencia quirúrgica** por perfo...

2. **`rad-correlato-01__c003`** — *3. Diagnósticos diferenciales rápidos por patrón radiológico* (`GENERAL` / `general`, BM25=`-4.7431`, fuentes: `SRC-ACR-COMM-2025, SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-ABDOMEN-2025, SRC-SP-AMI-2023, SRC-SP-ICH-2026`)
   > | Patrón en imagen | Diferenciales principales a priorizar según clínica | | :--- | :--- | | **Consolidación alveolar focal** | Neumonía bacteriana, atelectasia segmentaria, infarto pulmonar, contusión pulmonar (trauma),...

3. **`rad-correlato-01__c002`** — *2. Mapeo práctico: motivo de consulta → hallazgos esperados, alternativos y paso sugerido* (`GENERAL` / `general`, BM25=`-4.1679`, fuentes: `SRC-ACR-COMM-2025, SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-ABDOMEN-2025, SRC-SP-AMI-2023, SRC-SP-ICH-2026`)
   > - **Hallazgos esperados en RX tórax:** consolidación lobar o multifocal con o sin broncograma aéreo; eventual derrame paraneumónico. - **Hallazgos alternativos importantes:** edema pulmonar cardiogénico, atelectasia obst...

### 10. Consulta: `derrame pleural signo del menisco` (esperado: `RX` / `torax`)

1. **`rad-rx-torax-02__c005`** — *5. Derrame pleural* (`RX` / `torax`, BM25=`-8.0468`, fuentes: `SRC-FLEISCHNER-GLOSS-2024, SRC-IDKD-CHEST-2025, SRC-SP-LUNG-2026, SRC-SP-PTX-2025, SRC-SP-PLEFF-2024, SRC-BTS-PLEURA-2023`)
   > - **Hallazgos clásicos en bipedestación:** borramiento del ángulo costofrénico con contorno superior cóncavo ascendente hacia la pared torácica lateral (**signo del menisco**). Los derrames pequeños se detectan primero e...

2. **`rad-informes-01__c005`** — *5. Ejemplos de referencia de informes (normales y anormales — casos ficticios)* (`GENERAL` / `general`, BM25=`-1.6174`, fuentes: `SRC-ESR-SR-2023, SRC-ESR-GP-2011, SRC-ACR-COMM-2025, SRC-RSNA-RADREPORT`)
   > > **BORRADOR GENERADO POR IA — PENDIENTE DE REVISIÓN Y FIRMA MÉDICA**   > **Estudio:** Radiografía de tórax (proyecciones PA y lateral).   > **Indicación clínica:** Control preoperatorio / tos seca leve de 5 días, sin fi...

3. **`rad-rx-torax-03__c003`** — *2. Hallazgos orientativos por patología torácica frecuente* (`RX` / `torax`, BM25=`-1.5744`, fuentes: `SRC-SP-LUNG-2026, SRC-SP-PE-2023, SRC-SP-CONTUS-2024, SRC-SP-PLEFF-2024, SRC-MINSALUD-NAC-2021`)
   > - **Patrones frecuentes:** consolidación lobar o segmentaria con broncograma aéreo (clásica en etiología bacteriana típica), bronconeumonía parcheada multifocal o patrón intersticial/vidrio esmerilado bilateral (más frec...

