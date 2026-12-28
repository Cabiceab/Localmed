# Storyboard · Radiología

**Duración objetivo:** 45–90 s  
**Imagen:** `scripts/record-demos/fixtures/rx_torax_demo.png`, placa ficticia marcada como demo.  
**Caso ficticio:** hombre de 62 años, tos, fiebre y disnea; sospecha de neumonía.

## Pasos

1. **Lista de trabajo.** Abrir Radiología y crear un estudio nuevo.
2. **Carga y vista previa.** Subir el PNG, pulsar **Cargar y previsualizar**, usar zoom y el preset de parénquima. La vista previa debe verse en el visor.
3. **Primer nivel.** Hospital local con un equipo de RX, sin TC ni radiólogo de turno.
4. **Escalas.** El médico introduce rasgos y calcula TI-RADS y BI-RADS. El sistema no asigna la categoría a partir de los píxeles.
5. **Análisis y exportación.** Borrador de informe, aviso de que no hay modelo de visión, exportar PDF.
6. **Cuarto nivel.** Calcular Lung-RADS sobre un nódulo descrito por el médico y Bosniak I de un quiste simple.

## Texto en pantalla

- Paso 1: Abrir Radiología y la lista de trabajo
- Paso 2: Cargar una RX de tórax ficticia y previsualizar
- Paso 3: Primer nivel · RX simple, sin TC ni informe previo
- Paso 4: El médico calcula escalas; el sistema no las asigna solo desde los píxeles
- Paso 5: Análisis, borrador de informe y exportación
- Paso 6: Cuarto nivel · Lung-RADS con nódulo descrito por el médico
- La vista previa funciona con PNG; un hallazgo crítico lo confirma y firma el médico

## Cierre

Herramienta de apoyo a la decisión clínica; no reemplaza el juicio médico.
