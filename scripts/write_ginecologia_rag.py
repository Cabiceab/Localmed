#!/usr/bin/env python3
"""Documentos RAG nuevos de Ginecología y Obstetricia. Síntesis original. Pendiente de revisión médica."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "knowledge-base" / "sources" / "ginecologia_obstetricia"

DOCS = {
    "urgencias-ginecoobstetricas/hemorragia-posparto-oms-2025.md": """---
id: obgyn-hpp-oms-2025
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Hemorragia posparto: prevención, diagnóstico y tratamiento

> Borrador pendiente de revisión médica. Síntesis original.

## Diagnóstico (OMS 2023 y guía consolidada 2025)
- Medir la pérdida de sangre. No confiar solo en la estimación visual.
- Hemorragia posparto: pérdida ≥ 500 mL, o ≥ 300 mL con un signo hemodinámico anormal (pulso > 100, índice de choque > 1, PAS < 100 o PAD < 60 mmHg), lo que ocurra primero en las primeras 24 horas. Vigilancia especial en las primeras 2 horas.
- La GPC de Colombia 2013 activa código rojo ante hemorragia posparto con cualquier grado de choque. Ambos enfoques exigen actuar pronto.

## Prevención
- Útero-tónico para todas las mujeres en el alumbramiento. Oxitocina 10 UI IM o IV es la de elección.
- Carbetocina 100 μg si no hay cadena de frío. Misoprostol 400-600 μg VO si no hay oxitocina ni carbetocina.
- El ácido tranexámico no se recomienda para prevenir la hemorragia, ni en parto vaginal ni en cesárea (OMS 2025).

## Tratamiento: paquete MOTIVE
- Masaje uterino.
- Oxitocina IV como uterotónico de tratamiento.
- Ácido tranexámico 1 g IV en 10 minutos, dentro de las 3 horas del parto. Repetir 1 g si el sangrado sigue a los 30 minutos o reaparece en 24 horas. No usarlo después de 3 horas.
- Líquidos IV.
- Examen del canal del parto.
- Escalar el cuidado si no cede.
- Si la oxitocina no está o no responde: ergometrina, combinación o misoprostol sublingual 800 μg, según disponibilidad y contraindicaciones. La ergometrina se evita en hipertensión.

## Primer nivel
- Pedir ayuda, dos venas, oxígeno, masaje, oxitocina, ácido tranexámico y traslado.
- Índice de choque obstétrico = FC / PAS. ≥ 0.9 alerta; ≥ 1.1 compromiso grave (Nathan 2015; FIGO 2022).

## Fuentes
- WHO consolidated guidelines for the prevention, diagnosis and treatment of postpartum haemorrhage. OMS. 2025.
- WHO recommendations on postpartum blood loss and treatment bundle. OMS. 2023.
- GPC complicaciones del embarazo, parto o puerperio. MinSalud Colombia. 2013.
""",
    "obstetricia-mmf/preeclampsia-isshp-2021-y-acog.md": """---
id: obgyn-preeclampsia-isshp
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Trastornos hipertensivos del embarazo

> Borrador pendiente de revisión médica. Síntesis original.

## Definiciones
- Hipertensión: PAS ≥ 140 o PAD ≥ 90 mmHg.
- ACOG PB 222: hipertensión gestacional si aparece después de la semana 20 sin proteinuria ni criterios de severidad. Preeclampsia si hay proteinuria o daño de órgano.
- ISSHP 2021: la preeclampsia puede diagnosticarse por disfunción materna de órgano o disfunción uteroplacentaria, no solo por proteinuria. ISSHP no recomienda clasificar la preeclampsia como leve o grave durante el embarazo, porque puede empeorar rápido.
- Criterios de severidad ACOG: PA ≥ 160/110, plaquetas < 100.000, creatinina > 1.1 mg/dL, transaminasas al doble, edema pulmonar, cefalea nueva que no cede o síntomas visuales.

## Prevención
- ACOG: aspirina 81 mg/día si hay un factor de alto riesgo, idealmente entre semana 12 y 28, y continuarla hasta el parto.
- OMS 2021: aspirina 75 mg/día en riesgo moderado o alto.
- ISSHP 2021: aspirina 150 mg en la noche si hubo tamizaje multivariable; 100-162 mg si el tamizaje fue clínico. Iniciar antes de semana 16 y suspender hacia la semana 36.
- Estas dosis no son iguales. En Colombia, seguir la GPC local y dejar constancia de la dosis usada.
- Calcio 1.5-2 g/día si la ingesta es baja (OMS). Separarlo del hierro.

## Tratamiento de PA ≥ 160/110
- Iniciar en 30-60 minutos. Labetalol IV, hidralazina IV o nifedipino de liberación inmediata VO (ACOG).
- Sulfato de magnesio para eclampsia y para prevenirla cuando hay criterios de severidad. GPC Colombia: carga 4 g IV en 10-15 min y 1 g/hora. ACOG: carga 4-6 g y 1-2 g/hora.
- No expandir volumen de rutina.

## Fuentes
- ACOG Practice Bulletin 222, 2020, reafirmado 2026.
- ISSHP 2021. Pregnancy Hypertension 2022.
- WHO antiplatelet agents for pre-eclampsia. 2021.
- GPC MinSalud Colombia. 2013.
""",
    "obstetricia-mmf/parto-rpm-y-movimientos-fetales.md": """---
id: obgyn-parto-rpm-movimientos
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Trabajo de parto, rotura de membranas y movimientos fetales

> Borrador pendiente de revisión médica. Síntesis original.

## Trabajo de parto (OMS, guía de atención del parto 2020)
- La fase activa empieza a los 5 cm, no a los 4 cm del partograma previo.
- Una dilatación menor de 1 cm/hora, sola, no indica intervención.
- La fase activa suele durar hasta 12 horas en el primer parto y 10 horas en los siguientes.

## Rotura de membranas (ACOG PB 217, reafirmado 2026)
- A término: hacia el parto, con profilaxis de estreptococo si corresponde.
- Entre 24+0 y 33+6: manejo expectante si no hay infección, antibiótico de latencia, corticoide y sulfato de magnesio para neuroprotección si el parto es inminente antes de 32 semanas.
- Esquema de latencia del estudio citado por ACOG: ampicilina 2 g IV cada 6 horas y eritromicina 250 mg IV cada 6 horas por 48 horas, luego amoxicilina 250 mg VO cada 8 horas y eritromicina 333 mg VO cada 8 horas, hasta completar 7 días.
- No hacer tactos repetidos. Fiebre o líquido fétido: infección intraamniótica, antibiótico y terminación.

## Movimientos fetales
- Si la madre deja de sentir movimientos, auscultar y remitir el mismo día para monitoría.
- Buscar sangrado, dolor, líquido y presión arterial.

## Fuentes
- WHO Labour Care Guide user's manual. 2020.
- ACOG Practice Bulletin 217. 2020, reafirmado 2026.
- GPC MinSalud Colombia. 2013.
""",
    "obstetricia-mmf/hiperemesis-diabetes-y-control-prenatal.md": """---
id: obgyn-hiperemesis-dmg-cpn
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Control prenatal, hiperémesis y diabetes gestacional

> Borrador pendiente de revisión médica. Síntesis original.

## Control prenatal
- Resolución 3280 de 2018: ruta materno perinatal. Tamizaje de sífilis, VIH, hepatitis B, anemia y bacteriuria según la ruta.
- OMS 2016: hierro 30-60 mg/día y ácido fólico 400 μg. Si hay anemia, hierro 120 mg/día hasta normalizar. Calcio si la ingesta es baja.
- Datación: la ecografía del primer trimestre es más precisa que la FUM si hay duda.

## Náuseas y vómito (ACOG PB 189, reafirmado 2024)
- Primera línea: piridoxina, sola o con doxilamina.
- PUQE: ≤ 6 leve, 7-12 moderado, ≥ 13 grave.
- Hiperémesis: vómito persistente, pérdida de al menos 5 % del peso, cetonas. Hidratar. Tiamina antes de dextrosa si el vómito es prolongado.
- Descartar mola, infección urinaria y otra causa de abdomen agudo.

## Diabetes gestacional
- GPC Colombia 2013: PTOG 75 g. Diagnóstico con un valor alterado: ayunas ≥ 92, 1 hora ≥ 180, 2 horas ≥ 153 mg/dL.
- ACOG PB 190 también acepta el enfoque de dos pasos. Hay diferencia entre guías; en Colombia se usa el de un paso de la GPC.
- Metas de tratamiento ACOG: ayuno < 95 mg/dL, 1 hora < 140 o 2 horas < 120 mg/dL.
- Insulina si no se alcanzan metas. Reclasificar posparto.

## Sífilis gestacional (INS 2024)
- Penicilina benzatínica 2.400.000 UI IM. Temprana: una dosis. Tardía o duración desconocida: semanal por 3 semanas.
- En alergia: desensibilización. No usar macrólidos en la gestante.
- Tratamiento adecuado para prevenir sífilis congénita: al menos una dosis 30 o más días antes del parto.

## Fuentes
- Resolución 3280 de 2018. MinSalud.
- WHO antenatal care. 2016.
- ACOG PB 189 y PB 190.
- INS protocolo de sífilis gestacional, versión 7, 2024.
""",
    "urgencias-ginecoobstetricas/sepsis-materna-smfm-2023.md": """---
id: obgyn-sepsis-smfm-2023
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Sepsis materna

> Borrador pendiente de revisión médica. Síntesis original.

- SMFM Consult Series #67 (2023, reafirmado 2025) reemplaza la serie #47.
- Sospechar sepsis si hay disfunción de órgano en una gestante o puérpera.
- Lactato en toda sospecha. > 2 mmol/L sugiere sepsis, pero en el trabajo de parto el lactato puede subir; interpretar con cautela.
- Cultivos antes del antibiótico si no retrasan el tratamiento.
- Antibiótico de amplio espectro, idealmente en la primera hora, si hay choque o alta sospecha.
- Buscar foco: útero, herida, vía urinaria, pulmón, mama.
- Control del foco: restos, absceso o infección intraamniótica pueden requerir terminación del embarazo o drenaje.

## Primer nivel
- Vía venosa, oxígeno, primera dosis de antibiótico si hay signos de gravedad y traslado.

## Fuentes
- SMFM Consult Series #67: Maternal sepsis. 2023.
""",
    "anticoncepcion-ssr/flujo-its-y-ulcera-genital.md": """---
id: obgyn-flujo-its-2021
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Flujo vaginal, EPI y úlcera genital

> Borrador pendiente de revisión médica. Síntesis original.

## Vaginosis (CDC 2021)
- Amsel: 3 de 4 criterios. Flujo homogéneo, pH > 4.5, aminas con KOH, células guía.
- Metronidazol 500 mg VO cada 12 horas por 7 días, o esquema vaginal.
- En embarazo tratar si hay síntomas. Evitar tinidazol.

## Candidiasis y tricomoniasis
- Candidiasis: antimicótico tópico. En embarazo no usar fluconazol oral.
- Tricomoniasis en la mujer: metronidazol 500 mg cada 12 horas por 7 días. Tratar a la pareja.

## EPI (CDC 2021)
- Ambulatorio leve o moderado: ceftriaxona 500 mg IM dosis única (1 g si ≥ 150 kg) + doxiciclina 100 mg cada 12 horas por 14 días + metronidazol 500 mg cada 12 horas por 14 días.
- Hospitalizar si hay embarazo, absceso, fiebre alta, vómito o falla del tratamiento oral.
- Parenteral: ceftriaxona 1 g IV cada 24 horas + doxiciclina 100 mg cada 12 horas + metronidazol 500 mg cada 12 horas.

## Úlcera
- Herpes: úlceras dolorosas. Sífilis: úlcera a menudo indolora. En embarazo, prueba de sífilis y penicilina el mismo día si es positiva.

## Fuentes
- CDC STI Treatment Guidelines. 2021.
- INS sífilis gestacional. 2024.
""",
    "endocrinologia-ginecologica/sangrado-amenorrea-sop-e-infertilidad.md": """---
id: obgyn-sua-amenorrea-sop
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Sangrado uterino, amenorrea, SOP e infertilidad

> Borrador pendiente de revisión médica. Síntesis original.

## Sangrado uterino (FIGO 2018)
- Sangrado anormal: alteración de frecuencia, duración, regularidad o volumen.
- Causas PALM-COEIN: pólipo, adenomiosis, leiomioma, malignidad, coagulopatía, ovulación, endometrio, iatrogenia, no clasificada.
- Sangrado agudo (ACOG CO 557, reafirmado): primero estabilidad. Tratamiento médico si está estable: estrógeno equino conjugado 25 mg IV cada 4-6 horas, anticonceptivo combinado o medroxiprogesterona en dosis repetidas, o ácido tranexámico, según contraindicaciones.

## Sangrado posmenopáusico
- Todo sangrado después de la menopausia se estudia. No atribuirlo solo a atrofia.

## Amenorrea
- Primero prueba de embarazo.
- Luego TSH, prolactina y, según el caso, FSH.

## SOP (guía internacional 2023)
- Rotterdam: 2 de 3 criterios, excluyendo otras causas.
- En adolescentes el diagnóstico es más estricto y no se usa ecografía de rutina.
- Ferriman-Gallwey: el corte depende de la población.

## Infertilidad (ACOG)
- Estudio a los 12 meses si es menor de 35 años, a los 6 meses desde los 35, y antes si tiene más de 40 o hay factor de riesgo.
- Incluir espermograma.

## Fuentes
- FIGO AUB systems 2018.
- ACOG Committee Opinion 557.
- International PCOS guideline 2023.
- ACOG infertility evaluation.
""",
    "oncologia-tracto-genital-inferior/masa-anexial-mama-y-cuello.md": """---
id: obgyn-masa-mama-cuello
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Masa anexial, mama y tamizaje de cuello

> Borrador pendiente de revisión médica. Síntesis original.

## Masa anexial
- Dolor súbito con vómito: torsión. El Doppler presente no la excluye.
- Posmenopausia, ascitis o masa compleja: sospecha oncológica. RMI 1 ≥ 200 orienta a remisión (RCOG GTG 34).
- Reglas simples IOTA: solo reglas B, probablemente benigna; solo reglas M, probablemente maligna; mixtas o ninguna, no concluyente.

## Mama
- Nódulo nuevo: examen de ambas mamas y axilas. No tranquilizar sin imagen según edad.
- Piel de naranja, retracción o secreción con sangre: remisión para biopsia.
- Mastitis: vaciamiento y antibiótico. Absceso: drenaje.

## Cuello uterino (Resolución 3280 de 2018)
- 25-29 años: citología esquema 1-3-3.
- 30-65 años: ADN-VPH esquema 1-5-5. Citología de triage si el VPH es positivo.
- Zona dispersa, 30-50 años: inspección visual y ver y tratar donde esté indicado.
- ASCCP 2019: colposcopia si el riesgo inmediato de NIC 3+ es ≥ 4 %. Tratamiento expedito preferido si el riesgo es ≥ 60 % en no gestantes de 25 años o más.

## Fuentes
- RCOG Green-top 34. 2016.
- Timmerman et al. IOTA simple rules. 2008.
- Resolución 3280 de 2018.
- ASCCP 2019.
""",
    "climaterio-menopausia/anticoncepcion-mec-2025-y-climaterio.md": """---
id: obgyn-mec-2025-climaterio
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Anticoncepción y climaterio

> Borrador pendiente de revisión médica. Síntesis original.

## Anticoncepción
- OMS MEC 6.ª edición, noviembre de 2025, reemplaza la 5.ª de 2015. Categorías 1 a 4.
- CDC US MEC 2024 es la adaptación de Estados Unidos y no reemplaza la guía OMS para Colombia, pero sirve para contrastar cambios recientes.
- Lactancia y combinados: en la MEC 2025, antes de 6 semanas posparto el método combinado es categoría 4. Solo progestágeno puede usarse antes, con categoría 2 en las primeras 6 semanas si lacta.
- DIU de cobre: categoría 1 si se inserta antes de 48 horas posparto; categoría 3 entre 48 horas y 4 semanas.
- Descartar embarazo si hay atraso. Dolor torácico, disnea o pierna hinchada con hormonas: pensar en trombosis.

## Climaterio (The Menopause Society 2022)
- La terapia hormonal es el tratamiento más eficaz de los sofocos moderados o intensos.
- Mejor relación beneficio-riesgo antes de los 60 años o dentro de los 10 años de la menopausia, sin contraindicaciones.
- Contraindicaciones: sangrado no estudiado, enfermedad hepática activa grave, cáncer sensible a estrógeno, enfermedad coronaria, ACV, infarto o tromboembolismo, y alto riesgo trombótico.
- Con útero, el estrógeno sistémico requiere progestágeno.
- Síntomas genitourinarios: estrógeno vaginal a dosis baja si no hay contraindicación.

## Fuentes
- WHO MEC, 6th edition. 2025.
- CDC US MEC. 2024.
- The Menopause Society hormone therapy position statement. 2022.
""",
    "obstetricia-mmf/escalas-nuevas-ginecologia.md": """---
id: obgyn-escalas-nuevas
modulo: ginecologia_obstetricia
estado: borrador_pendiente_revision_medica
idioma: es
---
# Escalas opcionales de Ginecología y Obstetricia

> Borrador pendiente de revisión médica. Ninguna escala es obligatoria.

- PUQE modificado: 3 ítems, total 3-15. ≤ 6 leve, 7-12 moderado, ≥ 13 grave.
- Amsel: ≥ 3 de 4 criterios diagnostica vaginosis.
- Apgar: 0-3 depresión grave, 4-6 moderada, 7-10 buena adaptación. No se espera al minuto para reanimar.
- HELLP de Tennessee: hemólisis, AST o ALT ≥ 70 y plaquetas < 100.000. Los 3 criterios = HELLP completo.
- PTOG 75 g: un valor alterado diagnostica diabetes gestacional según la GPC colombiana.
- Ferriman-Gallwey modificado: 9 áreas, 0-4 cada una. El corte de hirsutismo depende de la población.
- Rotterdam: 2 de 3 criterios.
- RCOG 37a: puntaje antenatal ≥ 4, considerar heparina desde el primer trimestre; puntaje 3, desde la semana 28. La declaración de septiembre de 2026 es interina e incluye IMC ≥ 50 con 4 puntos.
- Naegele: fecha probable de parto = FUM + 7 días − 3 meses + 1 año. Confirmar con ecografía si la FUM es dudosa.
- IOTA: clasificación benigna, maligna o no concluyente.

## Fuentes
- Ver sources.json del módulo, identificadores G33 a G51.
""",
}


def main() -> None:
    for rel, text in DOCS.items():
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.strip() + "\n", encoding="utf-8")
        print(path)


if __name__ == "__main__":
    main()
