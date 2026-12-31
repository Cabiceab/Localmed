"""Motivos de consulta adicionales de Ginecología y Obstetricia."""
from __future__ import annotations

from build_ginecologia_content import C, D, RF, S, SC


def extra_complaints():
    items = []
    items.append(C(
        id="hipertension_embarazo",
        label="Hipertensión en el embarazo",
        synonyms=["presion alta en el embarazo", "hipertension en el embarazo", "hipertensión en el embarazo", "preeclampsia", "presion alta embarazada", "cefalea en el embarazo", "hinchazon en el embarazo"],
        differentials=[
            D("htg", "Hipertensión gestacional", "common", 3.0, [("hipertension", 1.6, "Presión ≥ 140/90"), ("embarazo", 1.4, "Embarazo")], [("proteinuria", 1.2, "La proteinuria orienta a preeclampsia"), ("vision_preeclampsia", 1.4, "Síntomas visuales"), ("pa_severa_embarazo", 1.6, "Rango severo")], "PA ≥ 140/90 después de la semana 20, sin proteinuria ni daño de órgano.", "Confirmar PA, proteinuria, hemograma, creatinina y transaminasas.", requires_pregnancy=True),
            D("pe", "Preeclampsia", "cant_miss", 3.4, [("hipertension", 1.8, "Hipertensión"), ("proteinuria", 1.8, "Proteinuria"), ("edema_cara_manos", 1.0, "Edema de cara o manos"), ("embarazo", 1.2, "Embarazo o puerperio")], [], "Hipertensión después de la semana 20 con proteinuria o daño de órgano.", "Hospitalizar o remitir. No clasificar como leve si hay síntomas.", requires_pregnancy=True),
            D("pe_sev", "Preeclampsia con criterios de severidad", "cant_miss", 2.8, [("pa_severa_embarazo", 3.0, "PA ≥ 160/110"), ("vision_preeclampsia", 1.8, "Fosfenos o visión borrosa"), ("epigastralgia", 1.6, "Epigastralgia"), ("cefalea", 1.0, "Cefalea intensa")], [], "Cualquier criterio de severidad cambia la conducta.", "Antihipertensivo en 30-60 min si PA severa y sulfato de magnesio.", requires_pregnancy=True),
            D("eclampsia", "Eclampsia", "cant_miss", 2.0, [("convulsion_gestante", 3.4, "Convulsión"), ("convulsion", 2.4, "Crisis convulsiva")], [], "Convulsión en gestante o puérpera: eclampsia hasta demostrar lo contrario.", "Sulfato de magnesio, vía aérea y traslado.", requires_pregnancy=True),
            D("hellp", "Síndrome HELLP", "cant_miss", 1.8, [("epigastralgia", 1.8, "Dolor epigástrico"), ("dolor_hipocondrio_embarazo", 1.4, "Dolor en hipocondrio"), ("ictericia", 0.8, "Ictericia")], [], "Hemólisis, enzimas altas y plaquetas bajas.", "Hemograma, LDH, bilirrubina, AST/ALT.", requires_pregnancy=True),
            D("htac", "Hipertensión crónica", "common", 1.6, [("hipertension", 1.0, "Hipertensión")], [], "Hipertensión conocida antes de la semana 20.", "Revisar medicamentos. Evitar IECA y ARA-II en el embarazo.", requires_pregnancy=True),
        ],
        red_flags=[
            RF("RF-HTA-SEV", "Presión arterial severa en el embarazo", ["pa_severa_embarazo"], "PA ≥ 160/110 mmHg en gestante o puérpera.", "Confirmar en 15 min e iniciar antihipertensivo de acción rápida.", "critica"),
            RF("RF-HTA-ECL", "Convulsión en embarazo o puerperio", ["convulsion", "convulsion_gestante"], "Sospecha de eclampsia.", "Sulfato de magnesio y traslado.", "critica"),
            RF("RF-HTA-SX", "Cefalea, síntomas visuales o epigastralgia con hipertensión", ["vision_preeclampsia", "epigastralgia"], "Criterios clínicos de severidad.", "Remisión obstétrica.", "alta"),
        ],
        scales=[SC("obgyn_preeclampsia_severidad", "Criterios de severidad de preeclampsia. Opcional.", ["hipertension", "embarazo", "siempre"]), SC("obgyn_hellp", "Criterios de HELLP si hay laboratorio. Opcional.", ["epigastralgia", "hipertension"]), SC("obgyn_meows", "MEOWS si hay deterioro. Opcional.")],
        questions=["¿De cuántas semanas está o hace cuántos días fue el parto?", "¿Hay cefalea, fosfenos o dolor en la boca del estómago?", "¿Ha tenido convulsiones?", "¿Siente movimientos fetales?"],
        management={
            "now": ["Confirmar la PA con brazalete adecuado. Si es ≥ 160/110, repetir en 15 minutos.", "Si la PA severa se confirma, iniciar nifedipino, labetalol o hidralazina según disponibilidad, en los primeros 30-60 minutos.", "Sulfato de magnesio si hay criterios de severidad o eclampsia, según protocolo local."],
            "workup_basic": ["PA, reflejos, frecuencia fetal, movimientos fetales"],
            "workup_lab": ["Proteinuria, hemograma, creatinina, AST, ALT"],
            "workup_imaging": ["Ecografía obstétrica si hay sospecha de compromiso fetal"],
            "refer": ["Remita preeclampsia, PA severa, síntomas neurológicos, eclampsia o puerperio con hipertensión."],
            "level1": ["En primer nivel: si hay nifedipino, puede dar la primera dosis mientras organiza el traslado. No deje a la paciente en observación domiciliaria."],
            "level4": ["En cuarto nivel: sulfato de magnesio, laboratorio de severidad y decisión del momento del parto."],
        },
        sources=S("acog222", "isshp", "gpc", "who_asa"),
    ))
    items.append(C(
        id="hemorragia_posparto",
        label="Hemorragia posparto",
        synonyms=["hemorragia posparto", "hemorragia postparto", "sangrado posparto", "sangrado despues del parto abundante", "codigo rojo", "código rojo"],
        differentials=[
            D("atonia_dx", "Atonía uterina", "common", 3.6, [("atonia", 2.6, "Útero blando"), ("sangrado_posparto", 1.4, "Sangrado posparto"), ("sangrado_abundante", 1.0, "Sangrado abundante")], [], "Causa más frecuente de hemorragia posparto.", "Masaje, oxitocina y vaciar vejiga.", requires_pregnancy=True),
            D("trauma_dx", "Desgarro del canal del parto", "cant_miss", 2.4, [("sangrado_posparto", 1.0, "Sangrado"), ("sangrado_abundante", 0.8, "Sangrado abundante")], [("atonia", 1.0, "Si el útero está contraído, buscar trauma")], "Sangrado con útero contraído: revisar cuello, vagina y periné.", "Revisión con buena luz y reparación.", requires_pregnancy=True),
            D("tejido_dx", "Retención de placenta o restos", "cant_miss", 2.2, [("placenta_retenida", 3.0, "No sale la placenta"), ("sangrado_posparto", 0.8, "Sangrado")], [], "Alumbramiento incompleto.", "Revisión uterina en un nivel con capacidad. Antibiótico si hay extracción manual.", requires_pregnancy=True),
            D("trombina_dx", "Coagulopatía", "cant_miss", 1.6, [("sangrado_posparto", 0.6, "Sangrado que no coagula"), ("dppni", 0.4, "Contexto de desprendimiento")], [], "Pensar en coagulopatía si el sangrado no cede y hay factores de riesgo.", "Fibrinógeno y coagulación. Remisión.", requires_pregnancy=True),
            D("rotura_dx", "Rotura uterina", "cant_miss", 1.4, [("cesarea_previa", 1.8, "Cesárea previa"), ("dolor_abdominal", 1.0, "Dolor"), ("shock", 1.2, "Choque")], [], "Dolor, choque o pérdida de la presentación, sobre todo con cicatriz uterina.", "Laparotomía urgente.", requires_pregnancy=True),
        ],
        red_flags=[
            RF("RF-HPP", "Hemorragia posparto", ["sangrado_posparto", "atonia", "sangrado_abundante"], "Sangrado posparto con riesgo de choque.", "Código rojo: masaje, oxitocina, ácido tranexámico y traslado.", "critica"),
            RF("RF-HPP-CHOQUE", "Choque posparto", ["hipotension", "shock", "sincope"], "Inestabilidad después del parto.", "Dos venas, oxígeno y traslado.", "critica"),
        ],
        scales=[SC("obgyn_shock_index", "Índice de choque obstétrico. Opcional."), SC("obgyn_meows", "MEOWS. Opcional.")],
        questions=["¿El útero está contraído?", "¿Salió completa la placenta?", "¿Hay desgarro visible?", "¿Cuánto tiempo pasó desde el parto?"],
        management={
            "now": ["Pedir ayuda y activar código rojo.", "Masaje uterino, oxitocina 10 UI y ácido tranexámico 1 g IV si el parto fue hace menos de 3 horas.", "Dos venas gruesas, oxígeno y cuantificar el sangrado."],
            "workup_basic": ["PA, FC, tono uterino, revisión del canal"],
            "workup_lab": ["Hemograma, fibrinógeno, pruebas cruzadas"],
            "workup_imaging": ["Ecografía si se sospechan restos y la paciente está estable"],
            "refer": ["Remita si el sangrado no cede, hay choque o no hay sangre disponible."],
            "level1": ["En primer nivel: masaje, oxitocina, misoprostol si no hay oxitocina, ácido tranexámico y traslado con vía venosa."],
            "level4": ["En cuarto nivel: segundo uterotónico, balón, revisión quirúrgica y protocolo de transfusión."],
        },
        sources=S("who_pph", "who_pph23", "figo_pph", "gpc"),
    ))
    items.append(C(
        id="trabajo_de_parto",
        label="Trabajo de parto",
        synonyms=["trabajo de parto", "contracciones", "estoy de parto", "dolor de parto", "rompí fuente y contracciones"],
        differentials=[
            D("tp_termino", "Trabajo de parto de término", "common", 3.4, [("contracciones_regulares", 1.8, "Contracciones regulares"), ("contracciones", 1.2, "Contracciones"), ("embarazo", 1.0, "Embarazo")], [("movimientos_disminuidos", 1.0, "Movimientos disminuidos cambian la prioridad")], "Contracciones regulares con cambios cervicales cerca del término.", "Valorar dilatación, frecuencia fetal y presentación.", requires_pregnancy=True),
            D("tp_pretermino", "Trabajo de parto pretérmino", "cant_miss", 2.8, [("contracciones", 1.2, "Contracciones antes de término"), ("salida_liquido", 0.8, "Salida de líquido")], [], "Contracciones antes de la semana 37.", "Confirmar edad gestacional. Remitir si hay dilatación o menos de 34 semanas.", requires_pregnancy=True),
            D("prp", "Rotura de membranas", "common", 2.0, [("salida_liquido", 2.4, "Salida de líquido"), ("liquido_amniotico", 1.6, "Líquido amniótico")], [], "Puede acompañar o preceder el trabajo de parto.", "Espéculo. No tacto repetido si no está en trabajo de parto.", requires_pregnancy=True),
            D("dppni_tp", "Desprendimiento de placenta", "cant_miss", 1.8, [("utero_lenoso", 2.4, "Útero leñoso"), ("sangrado_vaginal", 1.2, "Sangrado"), ("dolor_abdominal", 0.8, "Dolor continuo")], [], "Dolor continuo e hipertonía no son trabajo de parto normal.", "Monitoría y remisión.", requires_pregnancy=True),
            D("prolapso", "Prolapso de cordón", "cant_miss", 1.5, [("prolapso_cordon", 3.4, "Cordón visible o palpable"), ("bradicardia_fetal", 1.6, "Bradicardia fetal")], [], "Emergencia fetal.", "Elevar la presentación y cesárea inmediata.", requires_pregnancy=True),
        ],
        red_flags=[
            RF("RF-TP-FETAL", "Bradicardia fetal o prolapso de cordón", ["bradicardia_fetal", "prolapso_cordon"], "Sufrimiento fetal agudo.", "Reanimación intrauterina y parto inmediato.", "critica"),
            RF("RF-TP-SANGRADO", "Sangrado o útero leñoso en trabajo de parto", ["utero_lenoso", "sangrado_segunda_mitad"], "Desprendimiento o placenta previa.", "No tacto si hay sangrado de segunda mitad sin ecografía. Remisión.", "critica"),
        ],
        scales=[SC("obgyn_bishop", "Bishop si se plantea inducción. Opcional.", ["siempre"])],
        questions=["¿De cuántas semanas está?", "¿Cada cuánto son las contracciones?", "¿Salió líquido?", "¿Siente movimientos fetales?"],
        management={
            "now": ["Frecuencia fetal, presión arterial y presentación.", "La fase activa se documenta desde 5 cm según la guía de trabajo de parto de la OMS 2020.", "Acompañamiento, hidratación y analgesia según disponibilidad."],
            "workup_basic": ["Edad gestacional, dinámica uterina, frecuencia fetal"],
            "workup_lab": ["Hemoglobina y pruebas de ingreso si va a nacer en la institución"],
            "workup_imaging": ["Ecografía si la presentación no está clara"],
            "refer": ["Remita pretérmino, presentación anómala, sangrado, fiebre o sufrimiento fetal si no hay sala de partos."],
            "level1": ["En primer nivel: si el parto es inminente, atenderlo; si no, remitir con acompañante y vía venosa si hay riesgo."],
            "level4": ["En cuarto nivel: vigilancia con la guía de trabajo de parto, cesárea si hay indicación."],
        },
        sources=S("lcg", "gpc", "acog234"),
    ))
    items.append(C(
        id="ruptura_membranas",
        label="Salida de líquido en el embarazo",
        synonyms=["salida de liquido", "salida de líquido", "rompi fuente", "rompí fuente", "ruptura de membranas", "liquido amniotico"],
        differentials=[
            D("rpm_termino", "Rotura de membranas a término", "common", 3.2, [("salida_liquido", 2.0, "Salida de líquido"), ("embarazo", 1.0, "Embarazo")], [("liquido_fetido", 1.2, "Líquido fétido sugiere infección")], "Salida de líquido a las 37 semanas o más.", "Confirmar con espéculo. Inducir si no inicia el trabajo de parto.", requires_pregnancy=True),
            D("rpm_pretermino", "Rotura prematura de membranas pretérmino", "cant_miss", 3.0, [("salida_liquido", 1.6, "Salida de líquido antes de término")], [], "Rotura antes de la semana 37.", "Remitir. Antibiótico de latencia y corticoide según edad gestacional en el nivel que corresponda.", requires_pregnancy=True),
            D("corio", "Infección intraamniótica", "cant_miss", 2.2, [("fiebre", 2.0, "Fiebre"), ("liquido_fetido", 2.2, "Líquido fétido"), ("dolor_abdominal", 0.8, "Dolor uterino")], [], "Fiebre con rotura de membranas.", "Antibiótico y terminación del embarazo.", requires_pregnancy=True),
            D("flujo_rpm", "Flujo vaginal o pérdida de orina", "common", 1.6, [("flujo_vaginal", 1.6, "Flujo"), ("incontinencia", 1.4, "Pérdida de orina")], [("salida_liquido", 0.4, "La salida franca de líquido obliga a confirmar")], "No toda humedad es líquido amniótico.", "Espéculo y, si hay, prueba de líquido."),
            D("trabajo_rpm", "Trabajo de parto", "common", 1.8, [("contracciones", 1.8, "Contracciones")], [], "La rotura puede acompañarse de contracciones.", "Valorar dilatación.", requires_pregnancy=True),
        ],
        red_flags=[
            RF("RF-RPM-INF", "Fiebre o líquido fétido con rotura de membranas", ["fiebre", "liquido_fetido"], "Sospecha de infección intraamniótica.", "Antibiótico y remisión para terminar el embarazo.", "critica"),
            RF("RF-RPM-PRET", "Rotura de membranas", ["salida_liquido", "liquido_amniotico", "rpm"], "Rotura de membranas con riesgo de parto pretérmino e infección si es antes de término.", "Remisión a un centro con cuidado neonatal si es pretérmino.", "alta"),
        ],
        scales=[SC("obgyn_meows", "MEOWS si hay fiebre o deterioro. Opcional.", ["fiebre"])],
        questions=["¿De cuántas semanas está?", "¿El líquido es claro o tiene mal olor?", "¿Hay fiebre o contracciones?", "¿Siente movimientos fetales?"],
        management={
            "now": ["Espéculo. Evitar tactos repetidos.", "Frecuencia fetal y temperatura.", "Si es pretérmino, remitir sin demora."],
            "workup_basic": ["Edad gestacional, temperatura, frecuencia fetal"],
            "workup_lab": ["Hemograma si hay fiebre", "Cultivo de estreptococo del grupo B según protocolo"],
            "workup_imaging": ["Ecografía para líquido residual y presentación"],
            "refer": ["Remita rotura pretérmino, fiebre, líquido fétido o presentación no cefálica."],
            "level1": ["En primer nivel: confirmar, no hacer tactos repetidos y remitir si es pretérmino o hay infección."],
            "level4": ["En cuarto nivel: antibiótico de latencia si es pretérmino, corticoide y vigilancia de infección."],
        },
        sources=S("acog217", "gpc"),
    ))
    items.append(C(
        id="movimientos_fetales",
        label="Disminución de movimientos fetales",
        synonyms=["no siente al bebe", "no siente al bebé", "movimientos disminuidos", "dejo de sentir movimientos", "el bebe no se mueve", "menos movimientos fetales"],
        differentials=[
            D("mf_normal", "Percepción disminuida transitoria", "common", 2.2, [("movimientos_disminuidos", 0.8, "Menos movimientos")], [("sangrado_vaginal", 1.2, "El sangrado no es percepción transitoria"), ("dolor_abdominal", 0.8, "Dolor")], "A veces la madre percibe menos movimientos sin que haya compromiso.", "Contar movimientos y auscultar. Si persiste, monitoría.", requires_pregnancy=True),
            D("mf_sufrimiento", "Compromiso fetal", "cant_miss", 3.2, [("movimientos_disminuidos", 1.8, "Movimientos ausentes o muy disminuidos"), ("bradicardia_fetal", 2.2, "Frecuencia fetal anormal")], [], "Movimientos ausentes: evaluar de inmediato.", "Frecuencia fetal y remisión para monitoría.", requires_pregnancy=True),
            D("mf_dppni", "Desprendimiento de placenta", "cant_miss", 1.8, [("dolor_abdominal", 1.4, "Dolor"), ("utero_lenoso", 2.0, "Útero leñoso"), ("sangrado_vaginal", 1.2, "Sangrado")], [], "Puede debutar con menos movimientos.", "No tacto si hay sangrado. Remisión.", requires_pregnancy=True),
            D("mf_pree", "Preeclampsia con compromiso fetal", "cant_miss", 1.7, [("hipertension", 1.8, "Hipertensión"), ("cefalea", 0.8, "Cefalea")], [], "La preeclampsia puede reducir movimientos.", "Presión arterial y proteinuria.", requires_pregnancy=True),
            D("mf_rpm", "Rotura de membranas", "common", 1.3, [("salida_liquido", 2.0, "Salida de líquido")], [], "Buscar prolapso de cordón si hay salida de líquido y menos movimientos.", "Espéculo y frecuencia fetal.", requires_pregnancy=True),
        ],
        red_flags=[
            RF("RF-MF-AUS", "Movimientos fetales ausentes", ["movimientos_disminuidos"], "Puede haber compromiso fetal.", "Auscultar y remitir para monitoría el mismo día.", "alta"),
            RF("RF-MF-BRADI", "Frecuencia fetal anormal", ["bradicardia_fetal"], "Bradicardia fetal.", "Reanimación intrauterina y traslado.", "critica"),
        ],
        scales=[],
        questions=["¿Desde cuándo siente menos movimientos?", "¿Hay sangrado, dolor o salida de líquido?", "¿Tiene presión alta?", "¿De cuántas semanas está?"],
        management={
            "now": ["Auscultar la frecuencia fetal.", "Preguntar sangrado, dolor, líquido y presión arterial.", "Si no se oye el corazón fetal, remitir de inmediato."],
            "workup_basic": ["Frecuencia fetal, PA, movimientos"],
            "workup_lab": ["Según hallazgos: proteinuria si hay hipertensión"],
            "workup_imaging": ["Monitoría fetal y ecografía en el nivel que las tenga"],
            "refer": ["Remita si los movimientos no vuelven, la frecuencia fetal es anormal o hay sangrado."],
            "level1": ["En primer nivel: auscultar y remitir el mismo día si la madre sigue sin sentir movimientos."],
            "level4": ["En cuarto nivel: monitoría, perfil biofísico y decisión de terminar el embarazo si hay compromiso."],
        },
        sources=S("gpc", "who_anc"),
    ))
    return items
