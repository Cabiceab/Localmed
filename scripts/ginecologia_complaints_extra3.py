"""Motivos ambulatorios de Ginecología y Obstetricia."""
from __future__ import annotations

from build_ginecologia_content import C, D, RF, S, SC


def extra_complaints_3():
    items = []
    items.append(C(
        id="nodulo_mamario",
        label="Nódulo o síntoma mamario",
        synonyms=["nodulo en el seno", "nódulo en el seno", "bolita en el seno", "masa en la mama", "nodulo mamario", "secrecion por el pezon"],
        differentials=[
            D("fibro", "Fibroadenoma o cambio fibroquístico", "common", 3.2, [("nodulo_mamario", 1.4, "Nódulo"), ("dolor_mamario_ph", 0.2, "")], [("piel_naranja", 1.8, "Cambios de piel"), ("secrecion_pezon", 1.0, "Secreción sanguinolenta")], "Nódulo móvil en mujer joven, sin signos de piel.", "Examen y ecografía o mamografía según edad."),
            D("quiste_m", "Quiste mamario", "common", 2.4, [("nodulo_mamario", 1.0, "Nódulo"), ("dolor_mamario_ph", 0.1, "")], [], "Nódulo que puede variar con el ciclo.", "Ecografía."),
            D("ca_mama", "Cáncer de mama", "cant_miss", 2.8, [("nodulo_mamario", 1.2, "Nódulo duro o fijo"), ("piel_naranja", 2.4, "Piel de naranja o retracción"), ("secrecion_pezon", 1.6, "Secreción sanguinolenta"), ("edad_mayor_50", 1.0, "Edad")], [], "Nódulo duro, cambios de piel o secreción con sangre.", "Imagen y remisión para biopsia. No tranquilizar sin estudio."),
            D("mastitis_n", "Mastitis o absceso", "common", 2.2, [("mastitis_signos", 2.4, "Mama roja y dolorosa"), ("fiebre", 1.2, "Fiebre")], [], "Inflamación, a menudo en lactancia.", "Vaciamiento, analgesia y antibiótico. Drenar si hay absceso."),
            D("galacto", "Ectasia ductal o papiloma", "common", 1.5, [("secrecion_pezon", 1.4, "Secreción por el pezón")], [("nodulo_mamario", 0.2, "")], "Secreción unilateral merece estudio.", "Imagen y citología o remisión según disponibilidad."),
        ],
        red_flags=[
            RF("RF-NM-CA", "Signos de sospecha de cáncer de mama", ["piel_naranja", "secrecion_pezon"], "Cambios de piel o secreción sanguinolenta.", "Remisión para imagen y biopsia.", "alta"),
            RF("RF-NM-ABS", "Mama roja con fiebre", ["mastitis_signos", "fiebre"], "Mastitis o absceso.", "Antibiótico y drenaje si hay colección.", "alta"),
        ],
        scales=[],
        questions=["¿Desde cuándo está el nódulo y cambia con la regla?", "¿Hay secreción, cambio de piel o ganglios?", "¿Está lactando?", "¿Hay antecedente familiar de cáncer de mama?"],
        management={
            "now": ["Examinar ambas mamas y axilas.", "No tranquilizar un nódulo nuevo sin imagen según edad.", "Si hay absceso fluctuante, remitir para drenaje."],
            "workup_basic": ["Examen mamario"],
            "workup_lab": ["No hay laboratorio de rutina para un nódulo"],
            "workup_imaging": ["Ecografía en menores de 30-35 años; mamografía desde la edad del programa"],
            "refer": ["Remita nódulo sospechoso, piel de naranja, secreción con sangre o absceso."],
            "level1": ["En primer nivel: examen y remisión para imagen si el nódulo persiste o es sospechoso."],
            "level4": ["En cuarto nivel: imagen, biopsia y manejo oncológico si se confirma."],
        },
        sources=S("res3280"),
    ))
    items.append(C(
        id="climaterio",
        label="Síntomas de climaterio",
        synonyms=["sofocos", "bochornos", "calores de la menopausia", "menopausia", "climaterio", "ya no me llega la regla y tengo calores"],
        differentials=[
            D("svm", "Síndrome vasomotor de la menopausia", "common", 3.6, [("sofocos", 2.4, "Sofocos"), ("sequedad_vaginal", 1.0, "Sequedad vaginal")], [("sangrado_posmenopausico", 1.6, "El sangrado no se atribuye al climaterio"), ("fiebre", 1.2, "La fiebre no es sofoco")], "Sofocos y cambios menstruales alrededor de la menopausia.", "Descartar otras causas si el cuadro es atípico. Terapia hormonal solo si no hay contraindicación."),
            D("tiroides_cl", "Hipertiroidismo", "common", 1.8, [("perdida_peso", 1.2, "Pérdida de peso"), ("palpitaciones", 1.6, "Palpitaciones")], [], "Calor y palpitaciones pueden ser tiroideos.", "TSH."),
            D("sangrado_cl", "Sangrado posmenopáusico", "cant_miss", 2.2, [("sangrado_posmenopausico", 3.0, "Sangrado después de la menopausia"), ("sangrado_vaginal", 1.2, "Sangrado")], [], "Todo sangrado posmenopáusico se estudia.", "Ecografía y estudio endometrial."),
            D("gsm", "Síndrome genitourinario de la menopausia", "common", 2.0, [("sequedad_vaginal", 2.2, "Sequedad"), ("dispareunia", 1.2, "Dispareunia"), ("incontinencia", 0.8, "Síntomas urinarios")], [], "Sequedad y dispareunia por hipoestrogenismo.", "Hidratante o estrógeno vaginal si no hay contraindicación."),
            D("otra_cl", "Otra causa de sofocos", "common", 1.2, [("fiebre", 1.4, "Fiebre"), ("perdida_peso", 0.8, "Pérdida de peso")], [], "Infección, fármaco o enfermedad sistémica.", "Historia de fármacos y signos de alarma."),
        ],
        red_flags=[
            RF("RF-CL-SAN", "Sangrado en la menopausia", ["sangrado_posmenopausico", "sangrado_vaginal"], "Descartar cáncer de endometrio.", "Estudio endometrial.", "alta"),
        ],
        scales=[],
        questions=["¿Cuándo fue la última regla?", "¿Hay sangrado después de un año sin regla?", "¿Los sofocos afectan el sueño?", "¿Hay antecedente de trombosis, cáncer de mama o enfermedad hepática?"],
        management={
            "now": ["Confirmar si hay sangrado posmenopáusico.", "Revisar contraindicaciones antes de hablar de terapia hormonal.", "Medidas no hormonales si la terapia está contraindicada."],
            "workup_basic": ["PA, IMC, examen mamario"],
            "workup_lab": ["TSH si el cuadro es atípico", "No se requiere FSH de rutina para diagnosticar menopausia después de los 45 años"],
            "workup_imaging": ["Ecografía si hay sangrado"],
            "refer": ["Remita sangrado posmenopáusico o síntomas que no mejoran."],
            "level1": ["En primer nivel: descartar sangrado y contraindicaciones; remitir si se plantea terapia hormonal y no hay experiencia local."],
            "level4": ["En cuarto nivel: terapia hormonal individualizada según The Menopause Society 2022."],
        },
        sources=S("nams"),
    ))
    items.append(C(
        id="anticoncepcion",
        label="Consulta de anticoncepción",
        synonyms=["anticonceptivo", "planificacion familiar", "planificación familiar", "quiero planificar", "pastillas anticonceptivas", "metodo anticonceptivo", "anticoncepcion de emergencia"],
        differentials=[
            D("inicio_ac", "Inicio o cambio de método anticonceptivo", "common", 3.6, [("anticoncepcion", 2.0, "Consulta de planificación")], [("sangrado_vaginal", 0.6, "El sangrado pide descartar otras causas")], "Consulta para elegir o cambiar método.", "Aplicar criterios de elegibilidad OMS 2025 y preferencia de la usuaria."),
            D("emergencia_ac", "Anticoncepción de emergencia", "common", 2.4, [("anticoncepcion", 1.0, "Relación sin protección")], [], "Relación sin protección reciente.", "Levonorgestrel o DIU de cobre según tiempo y elegibilidad. Descartar embarazo si hay atraso."),
            D("falla_ac", "Sospecha de falla del método", "cant_miss", 2.2, [("atraso_menstrual", 2.0, "Atraso"), ("nausea", 0.8, "Náuseas")], [], "Atraso con método en uso: descartar embarazo.", "Prueba de embarazo."),
            D("efecto_ac", "Efecto adverso del método", "common", 2.0, [("sangrado_vaginal", 1.2, "Sangrado irregular"), ("cefalea", 0.8, "Cefalea")], [], "Sangrado o cefalea con el método.", "Descartar embarazo y signos de alarma. Cambiar método si no se tolera."),
            D("contra_ac", "Condición que contraindica el método", "cant_miss", 1.8, [("hipertension", 1.4, "Hipertensión"), ("migraña_ph", 0.1, ""), ("anticoagulacion", 0.6, "Antecedente trombótico")], [], "Algunas condiciones hacen inseguro el método combinado.", "Revisar categoría MEC antes de reiniciar estrógeno."),
        ],
        red_flags=[
            RF("RF-AC-EMB", "Atraso menstrual en usuaria de anticonceptivo", ["atraso_menstrual"], "Descartar embarazo.", "Prueba de embarazo.", "alta"),
            RF("RF-AC-TEV", "Dolor de pierna, disnea o dolor torácico con método hormonal", ["dolor_toracico", "disnea", "edema_unilateral"], "Posible trombosis.", "Suspender valoración ambulatoria simple y evaluar urgencia.", "critica"),
        ],
        scales=[],
        questions=["¿Qué método usa y desde cuándo?", "¿Hay posibilidad de embarazo?", "¿Tiene migraña con aura, hipertensión o antecedente de trombosis?", "¿Está lactando o en posparto?"],
        management={
            "now": ["Descartar embarazo si hay atraso.", "Revisar criterios de elegibilidad antes de un método combinado.", "Ofrecer método según preferencia y condición médica."],
            "workup_basic": ["PA", "Prueba de embarazo si hay atraso"],
            "workup_lab": ["No se exige laboratorio de rutina para iniciar la mayoría de métodos"],
            "workup_imaging": ["No se requiere imagen de rutina"],
            "refer": ["Remita si hay sospecha de trombosis o complicación del DIU."],
            "level1": ["En primer nivel: consejería, PA y entrega del método disponible si es elegible."],
            "level4": ["En cuarto nivel: inserción de DIU o implante y manejo de complicaciones."],
        },
        sources=S("mec", "usmec", "res3280"),
    ))
    items.append(C(
        id="infertilidad",
        label="Dificultad para lograr embarazo",
        synonyms=["no puedo quedar en embarazo", "infertilidad", "no logra embarazo", "buscamos bebe", "esterilidad"],
        differentials=[
            D("anovul", "Anovulación", "common", 3.0, [("oligomenorrea", 2.0, "Ciclos irregulares"), ("amenorrea", 1.4, "Amenorrea"), ("deseo_embarazo", 1.0, "Búsqueda de embarazo")], [], "Ciclos irregulares: causa frecuente.", "TSH, prolactina y valoración de ovulación."),
            D("sop_inf", "Síndrome de ovario poliquístico", "common", 2.6, [("oligomenorrea", 1.4, "Oligomenorrea"), ("hirsutismo", 1.6, "Hirsutismo"), ("acne", 0.8, "Acné")], [], "Anovulación con hiperandrogenismo.", "Criterios de Rotterdam y estudio metabólico."),
            D("tubarica", "Factor tubárico", "common", 2.2, [("deseo_embarazo", 0.8, "Infertilidad"), ("dolor_pelvico", 0.8, "Antecedente de EPI o dolor")], [], "Antecedente de EPI, cirugía o endometriosis.", "Remisión para estudio de permeabilidad tubárica."),
            D("masculino", "Factor masculino", "common", 2.4, [("deseo_embarazo", 1.0, "Infertilidad de la pareja")], [], "El estudio de la pareja incluye semen.", "Espermograma."),
            D("edad_inf", "Disminución de reserva ovárica", "common", 2.0, [("edad_mayor_50", 0.2, ""), ("deseo_embarazo", 0.8, "Edad reproductiva avanzada")], [], "La edad de la mujer cambia el tiempo de estudio.", "Remisión antes si tiene 35 años o más."),
            D("endo_inf", "Endometriosis", "common", 1.8, [("dismenorrea_ciclica", 1.8, "Dismenorrea"), ("dispareunia", 1.2, "Dispareunia")], [], "Dolor y dificultad para concebir.", "Examen, ecografía y remisión."),
        ],
        red_flags=[
            RF("RF-INF-DOLOR", "Infertilidad con dolor pélvico intenso o masa", ["dolor_pelvico", "masa_anexial"], "Puede haber endometriosis, EPI o masa.", "Estudio y remisión.", "alta"),
        ],
        scales=[SC("obgyn_rotterdam", "Rotterdam si hay ciclos irregulares. Opcional.", ["oligomenorrea", "hirsutismo"])],
        questions=["¿Cuánto tiempo llevan buscando embarazo?", "¿Los ciclos son regulares?", "¿Hay dolor con la regla o antecedente de infección pélvica?", "¿Qué edad tiene?"],
        management={
            "now": ["Confirmar tiempo de búsqueda: 12 meses antes de 35 años, 6 meses desde los 35, y antes si hay más de 40 o factor de riesgo.", "Ácido fólico preconcepcional.", "Estudio de ambos miembros de la pareja."],
            "workup_basic": ["Historia menstrual y examen"],
            "workup_lab": ["TSH, prolactina", "Espermograma"],
            "workup_imaging": ["Ecografía pélvica"],
            "refer": ["Remita a estudio de fertilidad según edad y hallazgos."],
            "level1": ["En primer nivel: historia, ácido fólico y remisión para estudio de pareja."],
            "level4": ["En cuarto nivel: estudio hormonal, semen, permeabilidad y manejo especializado."],
        },
        sources=S("acog781", "pcos"),
    ))
    items.append(C(
        id="control_prenatal",
        label="Control prenatal",
        synonyms=["control prenatal", "estoy embarazada control", "primera consulta prenatal", "embarazo sin control"],
        differentials=[
            D("cpn_normal", "Embarazo de curso habitual", "common", 3.4, [("embarazo", 1.6, "Embarazo")], [("hipertension", 1.2, "La hipertensión saca del curso habitual"), ("sangrado_vaginal", 1.4, "Sangrado"), ("fiebre", 1.0, "Fiebre")], "Control para confirmar edad gestacional y tamizajes.", "PA, peso, altura uterina, tamizaje de anemia, sífilis, VIH y hepatitis B según la ruta."),
            D("cpn_riesgo", "Embarazo con factor de riesgo", "common", 2.4, [("hipertension", 1.4, "Hipertensión"), ("cesarea_previa", 1.0, "Cesárea previa"), ("diabetes_ph", 0.1, "")], [], "Antecedente o hallazgo que cambia el seguimiento.", "Clasificar riesgo y remitir si el nivel no puede seguirlo."),
            D("cpn_anemia", "Anemia del embarazo", "common", 2.0, [("anemia", 2.2, "Anemia o palidez")], [], "Hemoglobina baja en el embarazo.", "Hierro. OMS: tratar con 120 mg de hierro elemental al día hasta normalizar."),
            D("cpn_sifilis", "Sífilis gestacional", "cant_miss", 1.8, [("ulcera_genital", 1.6, "Úlcera"), ("embarazo", 0.8, "Embarazo")], [], "Toda gestante se tamiza. Una prueba treponémica positiva se trata sin esperar.", "Penicilina benzatínica según estadio. Protocolo INS 2024."),
            D("cpn_itu", "Bacteriuria o infección urinaria", "common", 1.6, [("disuria", 1.8, "Disuria"), ("fiebre", 0.8, "Fiebre")], [], "La bacteriuria en el embarazo se trata.", "Urocultivo si está disponible."),
        ],
        red_flags=[
            RF("RF-CPN-HTA", "Hipertensión en control prenatal", ["hipertension", "pa_severa_embarazo"], "Puede ser preeclampsia.", "Confirmar PA y remitir si es ≥ 140/90 con síntomas o ≥ 160/110.", "alta"),
            RF("RF-CPN-SAN", "Sangrado en el control prenatal", ["sangrado_vaginal"], "Sangrado del embarazo.", "Valorar edad gestacional y remitir si es de segunda mitad o hay dolor.", "alta"),
        ],
        scales=[SC("obgyn_naegele", "Edad gestacional por FUM. Opcional. Confirmar con ecografía.", ["embarazo", "siempre"]), SC("obgyn_vte_rcog", "Riesgo de trombosis. Opcional.", ["embarazo"])],
        questions=["¿Cuál fue la fecha de la última regla?", "¿Ha tenido cesárea, preeclampsia o pérdida previa?", "¿Siente movimientos si ya pasó la semana 20?", "¿Tiene resultados de sífilis, VIH o hemoglobina?"],
        management={
            "now": ["Confirmar edad gestacional.", "Medir presión arterial y buscar signos de alarma.", "Ácido fólico, hierro y calcio según la guía prenatal y el riesgo."],
            "workup_basic": ["PA, peso, altura uterina, frecuencia fetal según edad"],
            "workup_lab": ["Hemoglobina, sífilis, VIH, hepatitis B, uroanálisis", "PTOG 75 g entre semana 24 y 28"],
            "workup_imaging": ["Ecografía del primer trimestre para datar", "Ecografía de detalle según la ruta"],
            "refer": ["Remita alto riesgo obstétrico, hipertensión, sangrado o movimientos disminuidos."],
            "level1": ["En primer nivel: control de bajo riesgo, tamizajes y remisión oportuna."],
            "level4": ["En cuarto nivel: control de alto riesgo y plan de parto."],
        },
        sources=S("res3280", "who_anc", "ins", "gpc"),
    ))
    items.append(C(
        id="diabetes_gestacional",
        label="Diabetes en el embarazo",
        synonyms=["diabetes gestacional", "azucar alta en el embarazo", "glucosa alta embarazada", "ptog alterada"],
        differentials=[
            D("dmg", "Diabetes gestacional", "common", 3.6, [("hiperglucemia", 2.0, "Glucemia alta"), ("embarazo", 1.2, "Embarazo")], [], "Diabetes diagnosticada en el embarazo.", "Nutrición, automonitoreo e insulina si no hay metas.", requires_pregnancy=True),
            D("dm_pre", "Diabetes previa al embarazo", "cant_miss", 2.4, [("hiperglucemia", 1.4, "Hiperglucemia"), ("poliuria", 1.0, "Poliuria"), ("polidipsia", 1.0, "Polidipsia")], [], "Hiperglucemia desde el inicio del embarazo.", "Control preconcepcional o temprano. Remisión.", requires_pregnancy=True),
            D("ceto_dm", "Cetoacidosis", "cant_miss", 1.6, [("vomito", 1.2, "Vómito"), ("dolor_abdominal", 1.0, "Dolor"), ("hiperglucemia", 1.4, "Hiperglucemia"), ("deshidratacion", 1.0, "Deshidratación")], [], "Emergencia. En el embarazo puede ocurrir con glucemias no tan altas.", "Hidratación, insulina y traslado.", requires_pregnancy=True),
            D("macrosomia", "Sospecha de feto grande", "common", 1.5, [("embarazo", 0.6, "Altura uterina mayor")], [], "Puede acompañar diabetes mal controlada.", "Ecografía y control glucémico.", requires_pregnancy=True),
        ],
        red_flags=[
            RF("RF-DM-CAD", "Hiperglucemia con vómito o deshidratación", ["vomito", "deshidratacion", "hiperglucemia"], "Posible cetoacidosis.", "Hidratación y traslado.", "critica"),
        ],
        scales=[SC("obgyn_iadpsg", "Interpretar PTOG 75 g. Opcional.", ["hiperglucemia", "siempre"])],
        questions=["¿El diagnóstico fue con PTOG de 75 g?", "¿Tiene diabetes desde antes del embarazo?", "¿Hay vómito, dolor o poca orina?", "¿Cómo están los controles de glucosa?"],
        management={
            "now": ["Confirmar el valor y los síntomas.", "Si hay vómito y deshidratación, no manejar como diabetes ambulatoria.", "Plan de alimentación y control."],
            "workup_basic": ["Glucometría, PA, altura uterina"],
            "workup_lab": ["PTOG 75 g si no está hecha", "HbA1c si se sospecha diabetes previa"],
            "workup_imaging": ["Ecografía de crecimiento"],
            "refer": ["Remita diabetes previa, mal control o sospecha de cetoacidosis."],
            "level1": ["En primer nivel: tamizaje, educación y remisión si requiere insulina o hay mal control."],
            "level4": ["En cuarto nivel: insulina, vigilancia fetal y plan de parto."],
        },
        sources=S("acog190", "gpc"),
    ))
    items.append(C(
        id="sangrado_posmenopausico",
        label="Sangrado después de la menopausia",
        synonyms=["sangrado despues de la menopausia", "sangrado después de la menopausia", "sangrado posmenopausico", "sangrado posmenopáusico", "volvi a sangrar despues de la menopausia"],
        differentials=[
            D("atrofia_pm", "Atrofia endometrial o vaginal", "common", 2.8, [("sangrado_posmenopausico", 1.2, "Sangrado posmenopáusico"), ("sequedad_vaginal", 1.2, "Sequedad")], [("sangrado_abundante", 1.0, "El sangrado abundante exige descartar cáncer")], "Causa frecuente, pero es diagnóstico de exclusión.", "Espéculo y ecografía de endometrio."),
            D("ca_endo", "Cáncer de endometrio", "cant_miss", 3.2, [("sangrado_posmenopausico", 1.8, "Sangrado posmenopáusico"), ("edad_mayor_50", 1.0, "Edad"), ("sangrado_abundante", 0.8, "Sangrado")], [], "Todo sangrado posmenopáusico se estudia.", "Ecografía y biopsia endometrial."),
            D("ca_cx_pm", "Cáncer de cuello", "cant_miss", 2.2, [("sangrado_poscoital", 1.6, "Sangrado poscoital"), ("sangrado_posmenopausico", 1.0, "Sangrado")], [], "Ver el cuello.", "Espéculo y biopsia si hay lesión."),
            D("polipo_pm", "Pólipo endometrial", "common", 2.0, [("sangrado_posmenopausico", 1.0, "Sangrado")], [], "Causa benigna frecuente.", "Ecografía y estudio histológico."),
            D("thm_pm", "Sangrado por terapia hormonal", "common", 1.6, [("sangrado_vaginal", 0.6, "Sangrado"), ("sofocos", 0.4, "Usa o usó hormonas")], [], "Puede haber sangrado con terapia, pero no se asume sin estudio si es nuevo o abundante.", "Revisar el esquema y estudiar si persiste."),
        ],
        red_flags=[
            RF("RF-PM-CA", "Sangrado posmenopáusico", ["sangrado_posmenopausico", "sangrado_vaginal"], "Descartar cáncer de endometrio o cuello.", "Espéculo, ecografía y remisión prioritaria.", "alta"),
            RF("RF-PM-INEST", "Sangrado posmenopáusico abundante", ["sangrado_abundante", "hipotension"], "Puede haber anemia o inestabilidad.", "Hemoglobina y remisión.", "alta"),
        ],
        scales=[],
        questions=["¿Cuánto tiempo llevaba sin regla?", "¿Usa terapia hormonal?", "¿El sangrado es con la relación?", "¿Hay pérdida de peso?"],
        management={
            "now": ["Espéculo.", "No atribuir el sangrado solo a atrofia sin estudio.", "Remisión prioritaria."],
            "workup_basic": ["Espéculo", "PA y signos de anemia"],
            "workup_lab": ["Hemoglobina"],
            "workup_imaging": ["Ecografía transvaginal de endometrio"],
            "refer": ["Todo sangrado posmenopáusico se remite para estudio endometrial."],
            "level1": ["En primer nivel: espéculo, hemoglobina y remisión prioritaria."],
            "level4": ["En cuarto nivel: ecografía, biopsia y manejo según histología."],
        },
        sources=S("figo_aub", "res3280"),
    ))
    items.append(C(
        id="ulcera_genital",
        label="Úlcera o lesión genital",
        synonyms=["ulcera genital", "úlcera genital", "llaga en genitales", "ampollas genitales", "verrugas genitales", "lesion en genitales"],
        differentials=[
            D("herpes", "Herpes genital", "common", 3.0, [("vesiculas_genitales", 2.4, "Vesículas o úlceras dolorosas"), ("ulcera_genital", 1.2, "Úlcera")], [], "Úlceras dolorosas agrupadas.", "Tratamiento antiviral según CDC 2021. En embarazo, manejo obstétrico."),
            D("sifilis_u", "Sífilis primaria", "cant_miss", 2.8, [("ulcera_genital", 1.6, "Úlcera indolora"), ("embarazo", 1.2, "Embarazo")], [], "Úlcera única indolora. En gestante es urgencia de salud pública.", "Prueba treponémica y penicilina. Protocolo INS 2024."),
            D("chancro", "Chancroide u otra ITS ulcerativa", "common", 1.4, [("ulcera_genital", 1.0, "Úlcera dolorosa")], [], "Úlcera dolorosa con adenopatía.", "Tratamiento sindrómico si no hay pruebas y seguimiento."),
            D("vph_u", "Verrugas genitales", "common", 2.2, [("verruga_genital", 2.6, "Verrugas")], [], "Lesiones verrugosas.", "Tratamiento local. Tamizaje de cuello según edad."),
            D("trauma_u", "Trauma o dermatosis", "common", 1.3, [("ulcera_genital", 0.6, "Lesión")], [("fiebre", 0.4, "")], "No toda lesión es ITS.", "Examen y seguimiento."),
        ],
        red_flags=[
            RF("RF-UG-EMB", "Úlcera genital en el embarazo", ["ulcera_genital", "embarazo"], "Descartar sífilis y herpes.", "Prueba de sífilis y tratamiento el mismo día si es positiva.", "alta"),
        ],
        scales=[],
        questions=["¿La lesión duele?", "¿Está embarazada?", "¿Hay flujo o dolor pélvico?", "¿La pareja tiene lesiones?"],
        management={
            "now": ["Examinar.", "Si está embarazada, prueba de sífilis el mismo día.", "Tratar sífilis con penicilina; no usar macrólidos en la gestante."],
            "workup_basic": ["Examen genital"],
            "workup_lab": ["Prueba treponémica y no treponémica", "VIH"],
            "workup_imaging": ["No se requiere de rutina"],
            "refer": ["Remita sífilis en embarazo si no hay penicilina o hay neurosífilis, y herpes con retención urinaria."],
            "level1": ["En primer nivel: prueba rápida de sífilis y primera dosis de penicilina si es positiva y no hay alergia."],
            "level4": ["En cuarto nivel: confirmación, desensibilización si hay alergia y seguimiento serológico."],
        },
        sources=S("cdc", "ins"),
    ))
    items.append(C(
        id="sintomas_urinarios_gine",
        label="Pérdida de orina o masa vaginal",
        synonyms=["se me escapa la orina", "incontinencia", "prolapso", "se me sale algo por la vagina", "masa vaginal"],
        differentials=[
            D("iue", "Incontinencia de esfuerzo", "common", 3.2, [("incontinencia", 1.8, "Pérdida de orina"), ("prolapso", 0.4, "")], [("disuria", 1.0, "La disuria orienta a infección"), ("fiebre", 1.0, "Fiebre")], "Pérdida con tos, risa o esfuerzo.", "Descartar infección. Ejercicios de piso pélvico."),
            D("iuu", "Incontinencia de urgencia", "common", 2.6, [("incontinencia", 1.4, "Pérdida de orina"), ("polaquiuria", 1.2, "Urgencia")], [], "Urgencia y pérdida antes de llegar al baño.", "Descartar infección y revisar fármacos."),
            D("itu_iu", "Infección urinaria", "common", 2.2, [("disuria", 2.0, "Disuria"), ("polaquiuria", 1.2, "Frecuencia"), ("incontinencia", 0.6, "Pérdida")], [], "Primero descartar infección.", "Parcial de orina."),
            D("prolapso_dx", "Prolapso de órganos pélvicos", "common", 2.8, [("prolapso", 2.6, "Sensación de masa vaginal")], [], "Masa que protruye.", "Examen. Remitir si hay úlcera, retención o el prolapso no se reduce."),
            D("fistula", "Fístula u otra causa de pérdida continua", "cant_miss", 1.3, [("incontinencia", 1.0, "Pérdida continua")], [], "Pérdida continua después de parto o cirugía.", "Remisión."),
        ],
        red_flags=[
            RF("RF-IU-RET", "Prolapso con retención o úlcera", ["prolapso", "oliguria"], "Puede haber retención o lesión de la mucosa.", "Remisión.", "alta"),
            RF("RF-IU-ITU", "Fiebre con síntomas urinarios", ["fiebre", "disuria"], "Posible pielonefritis.", "Tratar y remitir si está embarazada o hay compromiso.", "alta"),
        ],
        scales=[],
        questions=["¿La pérdida es con esfuerzo o con urgencia?", "¿Hay ardor o fiebre?", "¿Siente una masa vaginal?", "¿Hubo un parto reciente o cirugía?"],
        management={
            "now": ["Descartar infección.", "Examinar si hay masa.", "No atribuir pérdida continua a incontinencia simple."],
            "workup_basic": ["Parcial de orina si hay", "Examen pélvico"],
            "workup_lab": ["Urocultivo si hay síntomas o embarazo"],
            "workup_imaging": ["Ecografía si hay retención o masa dudosa"],
            "refer": ["Remita prolapso avanzado, fístula o infección alta."],
            "level1": ["En primer nivel: tratar infección no complicada y remitir prolapso sintomático."],
            "level4": ["En cuarto nivel: estudio urodinámico si está indicado y manejo de prolapso."],
        },
        sources=S("res3280", "cdc"),
    ))
    return items
