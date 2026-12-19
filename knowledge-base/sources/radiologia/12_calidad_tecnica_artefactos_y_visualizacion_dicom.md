---
doc_id: "rad-calidad-dicom-12"
title: "Calidad técnica, artefactos de imagen y visualización DICOM vs JPG/PNG"
modality: "GENERAL"
body_region: "general"
clinical_phase: "mvp"
topics:
  - "calidad técnica"
  - "artefactos radiológicos"
  - "visualización DICOM"
  - "VOI LUT ventana nivel"
  - "MONOCHROME1 MONOCHROME2"
  - "JPG PNG rango dinámico"
source_ids:
  - "SRC-DICOM-PS33-2025"
  - "SRC-IDKD-CHEST-2025"
  - "SRC-ACR-COMM-2025"
version: "1.0.0"
last_reviewed: "2026-12-19"
review_status: "pendiente_revision_radiologo"
---

# Calidad técnica, artefactos de imagen y visualización DICOM vs JPG/PNG

> **Nota de alcance:** Síntesis técnico-clínica original para el módulo de Radiología de MedLocal (100 % offline). Requiere revisión por médico radiólogo antes de uso asistencial.

## 1. Artefactos frecuentes que simulan patología o degradan la lectura

Reconocer artefactos técnicos antes de formular un diagnóstico diferencial evita falsos positivos y estudios innecesarios:

- **Pliegues cutáneos en RX de tórax portátil:** líneas curvilíneas de densidad blanda que suelen extenderse más allá de la pared torácica o terminar abruptamente dentro del hemitórax, con **vasculatura pulmonar visible por fuera de la línea**. Deben diferenciarse de la línea pleural visceral fina de un neumotórax, donde no existe trama broncovascular periférica.
- **Escápulas proyectadas y trenzas/ropa/electrodos:** las escápulas no abducidas pueden simular opacidades periféricas o líneas pleurales; trenzas de cabello, botones o cables de monitorización imitan nódulos pulmonares o calcificaciones.
- **Rotación y baja inspiración:** la rotación en RX de tórax genera hipertransparencia aparente unilateral (imitando neumotórax o embolismo) y distorsión mediastinal; la espiración agrupa la trama vascular basal simulando neumonía bibasal, congestión pulmonar o cardiomegalia falsa.
- **Subexposición y sobreexposición:** una placa subexpuesta ("blanda") exagera opacidades intersticiales y borra el espacio retrocardíaco; una placa sobreexpuesta ("quemada") puede ocultar vidrio esmerilado, nódulos tenues o líneas de fractura no desplazadas.
- **Artefactos de movimiento y colimación incompleta:** el borramiento cinético de contornos hemidiafragmáticos o corticales óseas impide descartar consolidaciones finas o fracturas sutiles; la amputación de ápices, ángulos costofrénicos o cúpulas diafragmáticas (en abdomen) vuelve el estudio técnicamente incompleto.
- **Compresión con pérdida (JPG / fotografías de pantalla):** las fotografías tomadas a un negatoscopio o monitor introducen patrón de moiré, reflejos, distorsión geométrica y pérdida severa de contraste en áreas oscuras y claras. Toda imagen no DICOM debe reportarse con la advertencia de limitación técnica.

## 2. Visualización DICOM frente a imágenes JPG/PNG de 8 bits

- **Rango dinámico (`BitsStored`):** los archivos DICOM diagnósticos almacenan habitualmente **10, 12 o 16 bits** por píxel (1 024 a 65 536 tonos de gris), mientras que JPG y PNG estándar solo almacenan **8 bits** (256 tonos). En un DICOM, el médico puede explorar parénquima pulmonar, espacio retrocardíaco y arcos costales en la misma imagen ajustando ventana y nivel sin perder detalle; en un JPG/PNG de 8 bits la información fuera del rango ya fue recortada.
- **Modality LUT (`RescaleSlope` y `RescaleIntercept`):** en Tomografía Computarizada (TC) transforma el valor crudo de píxel en **Unidades Hounsfield (UH)** mediante `UH = pixel * RescaleSlope + RescaleIntercept`, permitiendo ventanas reproducibles (pulmón, mediastino, abdomen, hueso, cerebro). En radiografía digital (CR/DX) no existen UH absolutas sino intensidades relativas del detector.
- **VOI LUT (`WindowCenter` y `WindowWidth`):** indica la presentación óptima definida por el equipo de adquisición. El visor debe abrir el estudio usando la VOI LUT nativa del DICOM y calcular los presets de RX como variaciones relativas a ese centro y ancho base.
- **`PhotometricInterpretation` (`MONOCHROME1` vs. `MONOCHROME2`):** en `MONOCHROME2` los valores altos son blancos (hueso/metal) y los bajos negros (aire). En `MONOCHROME1` ocurre lo contrario (valores altos = negro). Un visor radiológico debe invertir automáticamente la escala de grises cuando detecte `MONOCHROME1` para evitar confusión diagnóstica.
- **Calibración espacial (`PixelSpacing` / `ImagerPixelSpacing`):** permite mediciones en milímetros en DICOM (teniendo en cuenta la magnificación geométrica inherente a la proyección en RX). En JPG/PNG sin calibración física, las distancias solo son válidas en píxeles o como proporciones relativas (por ejemplo, relación cardiotorácica en RX PA).

## 3. Uso clínico de presets de ventana e inversión en radiografía y TC

- **RX de tórax:** ventana estándar para revisión global; ventana de parénquima (mayor contraste en tonos oscuros) para infiltrados tenues y líneas de neumotórax; ventana de mediastino/retrocardíaco (nivel más alto) para verificar punta de tubo endotraqueal, catéter venoso central, sonda nasogástrica y opacidades retrocardíacas; ventana ósea/inversión de escala de grises para fracturas costales y neumotórax apical fino.
- **RX de abdomen:** ventana estándar para patrón gaseoso y niveles hidroaéreos; ventana de aire libre subdiafragmático (nivel más bajo) para neumoperitoneo sutil; ventana de partes blandas para siluetas renales y líneas del psoas; ventana de alto contraste para litiasis y calcificaciones.
- **RX ósea:** ventana ósea estándar para alineación; ventana cortical de alto contraste para fisuras y trazos no desplazados; ventana de partes blandas para derrame articular, signo de la almohadilla grasa en codo y enfisema subcutáneo.
- **TC (Unidades Hounsfield):** pulmón (`WC -600 / WW 1500`), mediastino (`WC +40 / WW 350-400`), abdomen (`WC +40 / WW 400`), hueso (`WC +400 / WW 1500-2000`), cerebro (`WC +40 / WW 80`), subdural (`WC +75 / WW 215`).
