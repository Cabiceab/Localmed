"""Más motivos de consulta de Ginecología y Obstetricia."""
from __future__ import annotations

from build_ginecologia_content import C, D, RF, S, SC


def extra_complaints_2():
    items = []
    items.append(C(
        id="nauseas_embarazo",
        label="Náuseas y vómito en el embarazo",
        synonyms=["nauseas en el embarazo", "náuseas en el embarazo", "vomito en el embarazo", "vómito en el embarazo", "hiperemesis", "hiperémesis", "no tolera liquidos embarazada"],
        differentials=[
            D("nvp", "Náuseas y vómito del embarazo", "common", 3.4, [("nausea", 1.4, "Náuseas"), ("vomito", 1.2, "Vómito"), ("embarazo", 1.4, "Embarazo")], [("fiebre", 1.2, "La fiebre sugiere otra causa"), ("dolor_abdominal", 0.8, "Dolor abdominal")], "Síntomas del primer trimestre sin deshidratación grave.", "PUQE, hidratación oral y piridoxina.", requires_pregnancy=True),
            D("hg", "Hiperémesis gravídica", "cant_miss", 3.0, [("vomito_persistente", 2.4, "No tolera líquidos"), ("perdida_peso_embarazo", 1.6, "Pérdida de peso"), ("deshidratacion", 1.6, "Deshidratación"), ("vomito", 1.0, "Vómito")], [], "Vómito persistente con pérdida de peso o cetonas.", "Hidratación, tiamina antes de dextrosa y remisión si no tolera vía oral.", requires_pregnancy=True),
            D("mola_nv", "Enfermedad trofoblástica", "cant_miss", 1.6, [("vomito", 1.0, "Vómito intenso"), ("sangrado_vaginal", 1.2, "Sangrado"), ("hipertension", 1.0, "Hipertensión temprana")], [], "Hiperémesis intensa puede ser mola.", "Ecografía y beta-hCG.", requires_pregnancy=True),
            D("itu_nv", "Infección urinaria", "common", 1.8, [("disuria", 2.0, "Disuria"), ("fiebre", 1.2, "Fiebre"), ("dolor_lumbar", 1.0, "Dolor lumbar")], [], "La pielonefritis en el embarazo se hospitaliza.", "Parcial de orina y urocultivo.", requires_pregnancy=True),
            D("gastro_nv", "Gastroenteritis u otra causa médica", "common", 1.5, [("diarrea", 2.0, "Diarrea"), ("fiebre", 1.0, "Fiebre")], [], "Diarrea y fiebre alejan la náusea simple del embarazo.", "Hidratación y buscar signos de alarma."),
        ],
        red_flags=[
            RF("RF-NV-DES", "Vómito con deshidratación o intolerancia oral", ["vomito_persistente", "deshidratacion", "perdida_peso_embarazo"], "Riesgo de hiperémesis.", "Hidratación y remisión si no tolera líquidos.", "alta"),
        ],
        scales=[SC("obgyn_puqe", "PUQE para clasificar la gravedad. Opcional.", ["nausea", "vomito", "siempre"])],
        questions=["¿Puede retener líquidos?", "¿Ha bajado de peso?", "¿Hay dolor, fiebre o sangrado?", "¿De cuántas semanas está?"],
        management={
            "now": ["Valorar hidratación y peso.", "Primera línea: piridoxina, sola o con doxilamina.", "Si no tolera líquidos, hidratación IV y tiamina antes de la dextrosa."],
            "workup_basic": ["Peso, signos de deshidratación, PA"],
            "workup_lab": ["Cetonas en orina, electrolitos, TSH si el cuadro es grave"],
            "workup_imaging": ["Ecografía para descartar mola o embarazo múltiple"],
            "refer": ["Remita si no tolera la vía oral, hay pérdida de peso o alteración de electrolitos."],
            "level1": ["En primer nivel: suero oral si tolera; si no, vía venosa y remisión."],
            "level4": ["En cuarto nivel: hidratación, antiemético parenteral y soporte nutricional si persiste."],
        },
        sources=S("acog189", "gpc"),
    ))
    items.append(C(
        id="fiebre_puerperio",
        label="Fiebre en el embarazo o el puerperio",
        synonyms=["fiebre despues del parto", "fiebre después del parto", "fiebre posparto", "fiebre en el embarazo", "fiebre puerpera", "loquios fetidos"],
        differentials=[
            D("endometritis", "Endometritis puerperal", "common", 3.4, [("fiebre_posparto_clinica", 2.0, "Fiebre después del parto"), ("fiebre", 1.2, "Fiebre"), ("loquios", 1.4, "Loquios fétidos"), ("dolor_pelvico", 1.0, "Dolor uterino")], [], "Fiebre y útero doloroso en el puerperio.", "Antibiótico de amplio espectro y remisión si hay signos de sepsis.", requires_pregnancy=True),
            D("corio_f", "Infección intraamniótica", "cant_miss", 2.4, [("fiebre", 1.6, "Fiebre"), ("liquido_fetido", 1.8, "Líquido fétido"), ("embarazo", 1.0, "Embarazo")], [], "Fiebre durante el trabajo de parto o con membranas rotas.", "Antibiótico y terminar el embarazo.", requires_pregnancy=True),
            D("itu_f", "Pielonefritis", "cant_miss", 2.2, [("disuria", 1.4, "Disuria"), ("dolor_lumbar", 1.8, "Dolor lumbar"), ("fiebre", 1.2, "Fiebre")], [], "En el embarazo la pielonefritis requiere manejo hospitalario.", "Urocultivo y antibiótico. Remisión.", requires_pregnancy=True),
            D("mastitis_f", "Mastitis", "common", 2.0, [("mastitis_signos", 2.4, "Mama roja y dolorosa"), ("fiebre", 1.0, "Fiebre")], [], "Fiebre con mama inflamada.", "Analgesia, vaciamiento y antibiótico si no mejora o hay signos sistémicos."),
            D("iso_f", "Infección de herida o cesárea", "common", 1.8, [("fiebre", 1.0, "Fiebre"), ("cesarea_previa", 0.6, "Cesárea reciente")], [], "Revisar la herida.", "Curación y antibiótico si hay celulitis o dehiscencia."),
            D("sepsis_f", "Sepsis materna", "cant_miss", 2.0, [("hipotension", 2.2, "Hipotensión"), ("taquicardia_placeholder", 0.1, ""), ("alteracion_conciencia", 1.6, "Confusión"), ("fiebre", 1.0, "Fiebre")], [], "Fiebre con hipotensión o mal estado general.", "Lactato, cultivos y antibiótico en la primera hora.", requires_pregnancy=True),
        ],
        red_flags=[
            RF("RF-FP-SEP", "Fiebre con hipotensión o alteración de conciencia", ["hipotension", "alteracion_conciencia", "shock"], "Sospecha de sepsis materna.", "Antibiótico temprano y traslado.", "critica"),
            RF("RF-FP-LOQ", "Loquios fétidos con fiebre", ["loquios", "loquios_fetidos", "fiebre", "fiebre_posparto", "fiebre_posparto_clinica"], "Posible endometritis puerperal.", "Valorar útero y remitir si hay signos sistémicos.", "alta"),
        ],
        scales=[SC("obgyn_meows", "MEOWS ante deterioro materno. Opcional.", ["fiebre", "siempre"])],
        questions=["¿Hace cuántos días fue el parto o la cesárea?", "¿Los loquios tienen mal olor?", "¿Hay dolor lumbar, herida o mama roja?", "¿Hay mareo o confusión?"],
        management={
            "now": ["Signos vitales y buscar el foco: útero, herida, mama, orina, pulmón.", "Si hay hipotensión, líquidos y antibiótico sin esperar todos los cultivos.", "Remitir si hay signos de sepsis."],
            "workup_basic": ["Temperatura, PA, FC, FR, examen de útero, herida y mamas"],
            "workup_lab": ["Hemograma, lactato, cultivos si hay capacidad"],
            "workup_imaging": ["Ecografía si se sospechan restos o absceso"],
            "refer": ["Remita sepsis, endometritis que no mejora o pielonefritis en el embarazo."],
            "level1": ["En primer nivel: primera dosis de antibiótico si hay signos de gravedad y traslado."],
            "level4": ["En cuarto nivel: antibiótico IV, control del foco y cuidado intensivo si hay choque."],
        },
        sources=S("smfm", "gpc"),
    ))
    items.append(C(
        id="flujo_vaginal",
        label="Flujo vaginal",
        synonyms=["flujo vaginal", "leucorrea", "flujo", "secrecion vaginal", "secreción vaginal", "flujo con mal olor"],
        differentials=[
            D("vb", "Vaginosis bacteriana", "common", 3.2, [("flujo_maloliente", 2.2, "Olor a pescado o flujo gris"), ("flujo_vaginal", 1.0, "Flujo")], [("prurito_vulvar", 0.6, "El prurito intenso es más de candidiasis")], "Flujo gris homogéneo con mal olor.", "Criterios de Amsel si hay microscopio. Metronidazol si hay síntomas."),
            D("candida", "Candidiasis vulvovaginal", "common", 3.0, [("prurito_vulvar", 2.4, "Prurito"), ("flujo_grumoso", 2.0, "Flujo grumoso")], [], "Prurito y flujo blanco espeso.", "Antimicótico tópico. En embarazo no usar fluconazol oral."),
            D("trico", "Tricomoniasis", "common", 2.2, [("flujo_amarillo", 1.8, "Flujo amarillo o verdoso"), ("prurito_vulvar", 0.8, "Prurito"), ("flujo_maloliente", 0.8, "Mal olor")], [], "Flujo espumoso amarillo verdoso.", "Metronidazol 500 mg cada 12 horas por 7 días en la mujer. Tratar a la pareja."),
            D("cervicitis", "Cervicitis por clamidia o gonococo", "cant_miss", 2.0, [("flujo_amarillo", 1.2, "Flujo mucopurulento"), ("sangrado_poscoital", 1.4, "Sangrado poscoital"), ("dolor_pelvico", 0.8, "Dolor pélvico")], [], "Puede ascender a EPI.", "Prueba de embarazo y tratamiento según CDC si hay sospecha clínica."),
            D("epi_flujo", "Enfermedad pélvica inflamatoria", "cant_miss", 1.8, [("dolor_pelvico", 1.6, "Dolor pélvico"), ("fiebre", 1.4, "Fiebre"), ("dispareunia", 0.8, "Dispareunia")], [], "Flujo con dolor pélvico y fiebre.", "Tratamiento de EPI y remisión si es grave."),
            D("cuerpo_ext", "Cuerpo extraño u otra causa no infecciosa", "common", 1.0, [("flujo_maloliente", 0.6, "Flujo maloliente persistente")], [], "Pensar en cuerpo extraño si el flujo no cede, sobre todo en niñas.", "Espéculo o inspección."),
        ],
        red_flags=[
            RF("RF-FL-EPI", "Flujo con fiebre o dolor pélvico", ["fiebre", "dolor_pelvico"], "Posible EPI.", "Examen y tratamiento. Remitir si hay signos de gravedad.", "alta"),
        ],
        scales=[SC("obgyn_amsel", "Amsel si hay microscopio y pH. Opcional.", ["flujo_vaginal", "flujo_maloliente"])],
        questions=["¿Hay prurito, mal olor o dolor pélvico?", "¿Hay fiebre o sangrado?", "¿Está embarazada?", "¿La pareja tiene síntomas?"],
        management={
            "now": ["Examen con espéculo si es posible.", "Prueba de embarazo si hay dolor pélvico.", "Tratar según el aspecto del flujo y el riesgo de ITS."],
            "workup_basic": ["Espéculo, pH si hay cinta"],
            "workup_lab": ["Microscopía en fresco", "Pruebas de clamidia y gonococo si hay riesgo"],
            "workup_imaging": ["Ecografía si hay dolor pélvico intenso"],
            "refer": ["Remita EPI grave, absceso o flujo en gestante con dolor o fiebre."],
            "level1": ["En primer nivel: tratar vaginitis no complicada y remitir si hay dolor pélvico con fiebre."],
            "level4": ["En cuarto nivel: pruebas microbiológicas y manejo de EPI complicada."],
        },
        sources=S("cdc"),
    ))
    items.append(C(
        id="amenorrea",
        label="Ausencia de menstruación",
        synonyms=["no me llega la regla", "amenorrea", "atraso menstrual", "no menstrua", "falta de regla"],
        differentials=[
            D("emb_am", "Embarazo", "cant_miss", 3.6, [("atraso_menstrual", 1.6, "Atraso"), ("amenorrea", 1.4, "Amenorrea"), ("nausea", 0.8, "Náuseas")], [], "Primera causa que se debe descartar.", "Prueba de embarazo."),
            D("sop_am", "Síndrome de ovario poliquístico", "common", 2.6, [("oligomenorrea", 2.0, "Ciclos irregulares"), ("hirsutismo", 1.6, "Hirsutismo"), ("acne", 1.0, "Acné")], [], "Oligomenorrea con hiperandrogenismo.", "Descartar embarazo, TSH y prolactina. Criterios de Rotterdam."),
            D("tiroides_am", "Trastorno tiroideo o hiperprolactinemia", "common", 2.0, [("galactorrea", 2.2, "Galactorrea"), ("amenorrea", 0.8, "Amenorrea")], [], "Galactorrea orienta a prolactina.", "TSH y prolactina."),
            D("hipotal_am", "Amenorrea hipotalámica", "common", 1.8, [("perdida_peso", 1.6, "Pérdida de peso"), ("amenorrea", 0.8, "Amenorrea")], [], "Bajo peso, ejercicio intenso o estrés.", "Historia nutricional y descartar embarazo."),
            D("falla_am", "Insuficiencia ovárica prematura", "cant_miss", 1.4, [("sofocos", 1.8, "Sofocos"), ("amenorrea", 0.8, "Amenorrea")], [], "Amenorrea con síntomas de hipoestrogenismo antes de los 40 años.", "FSH y remisión a endocrinología ginecológica."),
            D("asherman", "Sinequias uterinas", "common", 1.1, [("amenorrea", 0.6, "Amenorrea después de legrado")], [], "Amenorrea después de un procedimiento uterino.", "Remisión para estudio de la cavidad."),
        ],
        red_flags=[
            RF("RF-AM-EMB", "Atraso menstrual: descartar embarazo", ["atraso_menstrual", "amenorrea"], "El embarazo es la primera causa.", "Prueba de embarazo.", "alta"),
        ],
        scales=[SC("obgyn_rotterdam", "Rotterdam si hay sospecha de SOP. Opcional.", ["oligomenorrea", "hirsutismo"]), SC("obgyn_ferriman", "Ferriman-Gallwey si hay hirsutismo. Opcional.", ["hirsutismo"])],
        questions=["¿Cuándo fue la última regla?", "¿Hay posibilidad de embarazo?", "¿Hay salida de leche, vello excesivo o sofocos?", "¿Bajó de peso o hace ejercicio intenso?"],
        management={
            "now": ["Prueba de embarazo.", "Historia de ciclos, peso, fármacos y síntomas de hiperandrogenismo."],
            "workup_basic": ["Prueba de embarazo", "IMC"],
            "workup_lab": ["TSH, prolactina", "FSH si hay sofocos o edad de riesgo"],
            "workup_imaging": ["Ecografía pélvica"],
            "refer": ["Remita si hay galactorrea, sospecha de tumor, o amenorrea primaria."],
            "level1": ["En primer nivel: prueba de embarazo y remisión si no se puede estudiar la causa."],
            "level4": ["En cuarto nivel: perfil hormonal y estudio de la cavidad si está indicado."],
        },
        sources=S("pcos", "acog781"),
    ))
    items.append(C(
        id="masa_anexial",
        label="Masa anexial",
        synonyms=["masa anexial", "quiste en el ovario", "quiste ovarico", "masa en el ovario", "tumor de ovario"],
        differentials=[
            D("quiste_fun", "Quiste funcional", "common", 3.2, [("masa_anexial", 1.4, "Masa anexial"), ("dolor_unilateral", 0.6, "Molestia leve")], [("ascitis", 1.6, "La ascitis aleja un quiste simple"), ("perdida_peso", 1.2, "Pérdida de peso")], "Quiste simple en edad fértil, a menudo hallazgo.", "Ecografía y control. Prueba de embarazo."),
            D("torsion_m", "Torsión anexial", "cant_miss", 2.4, [("dolor_subito", 2.2, "Dolor súbito"), ("vomito", 1.4, "Vómito"), ("masa_anexial", 1.0, "Masa")], [], "Masa con dolor súbito.", "Valoración quirúrgica urgente."),
            D("ecto_m", "Embarazo ectópico", "cant_miss", 2.2, [("atraso_menstrual", 1.6, "Atraso"), ("sangrado_vaginal", 1.2, "Sangrado"), ("dolor_pelvico", 1.0, "Dolor")], [], "Masa y prueba de embarazo positiva.", "Beta-hCG y ecografía."),
            D("endo_m", "Endometrioma", "common", 1.8, [("dismenorrea_ciclica", 1.6, "Dismenorrea"), ("dispareunia", 1.0, "Dispareunia"), ("masa_anexial", 0.8, "Masa")], [], "Masa con dolor cíclico.", "Ecografía y manejo del dolor."),
            D("ca_ov", "Cáncer de ovario", "cant_miss", 2.0, [("ascitis", 2.2, "Ascitis"), ("perdida_peso", 1.4, "Pérdida de peso"), ("edad_mayor_50", 1.2, "Posmenopausia"), ("masa_anexial", 0.8, "Masa")], [], "Masa compleja, ascitis o masa en posmenopausia.", "Remisión a ginecología oncológica. RMI e IOTA si hay datos."),
            D("ato_m", "Absceso tuboovárico", "cant_miss", 1.6, [("fiebre", 1.8, "Fiebre"), ("dolor_pelvico", 1.2, "Dolor"), ("flujo_vaginal", 0.8, "Flujo")], [], "Masa con fiebre y dolor.", "Antibiótico parenteral y remisión."),
        ],
        red_flags=[
            RF("RF-MA-TOR", "Masa con dolor súbito y vómito", ["dolor_subito"], "Posible torsión.", "Remisión quirúrgica.", "critica"),
            RF("RF-MA-ONC", "Masa con ascitis o sospecha de cáncer", ["ascitis", "perdida_peso"], "Sospecha oncológica.", "Remisión a ginecología oncológica.", "alta"),
        ],
        scales=[SC("obgyn_rmi1", "RMI 1 si hay CA-125 y ecografía. Opcional.", ["masa_anexial", "siempre"]), SC("obgyn_iota", "Reglas IOTA si hay ecografía. Opcional.", ["masa_anexial"])],
        questions=["¿Hay dolor súbito o vómito?", "¿Hay fiebre?", "¿Está en menopausia?", "¿Hay distensión o pérdida de peso?"],
        management={
            "now": ["Prueba de embarazo.", "Signos vitales y examen abdominal.", "Si hay dolor súbito, no demorar la remisión."],
            "workup_basic": ["Prueba de embarazo", "Examen pélvico si es posible"],
            "workup_lab": ["CA-125 en posmenopáusica con masa", "Hemograma si hay fiebre"],
            "workup_imaging": ["Ecografía pélvica"],
            "refer": ["Remita torsión, masa compleja, ascitis o masa en posmenopausia."],
            "level1": ["En primer nivel: prueba de embarazo y remisión si no hay ecografía o hay bandera roja."],
            "level4": ["En cuarto nivel: caracterizar la masa y definir cirugía o seguimiento."],
        },
        sources=S("rcog34", "cdc"),
    ))
    return items
