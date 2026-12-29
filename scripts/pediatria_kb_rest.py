"""Resto de motivos pediátricos, viñetas y escritura de archivos."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def extend(add, C, D, RF, SC, S):
    add(C(
        id="crup_pediatrico", label="Crup o estridor",
        synonyms=["crup", "tos perruna", "estridor", "laringitis", "tos de perro"],
        differentials=[
            D("crup_v", "Crup viral", "common", 3.4, [("tos_perruna", 2.2, "Tos perruna"), ("estridor", 1.8, "Estridor")], [("babeo", 1.6, "Babeo"), ("aspecto_toxico", 1.4, "Aspecto tóxico")], "Estridor y tos metálica, a menudo nocturnos.", "Dexametasona; adrenalina nebulizada si hay estridor en reposo."),
            D("epiglot", "Epiglotitis o infección bacteriana de vía aérea", "cant_miss", 1.6, [("babeo", 2.4, "Babeo"), ("posicion_tripode", 2.0, "Trípode"), ("aspecto_toxico", 1.8, "Aspecto tóxico"), ("fiebre", 1.0, "Fiebre alta")], [], "Niño tóxico, babeando, sin tos perruna típica.", "No examinar la faringe; vía aérea y traslado."),
            D("cuext_c", "Cuerpo extraño laríngeo", "cant_miss", 1.4, [("inicio_subito", 2.0, "Inicio súbito"), ("cuerpo_extrano_via_aerea", 2.4, "Atragantamiento")], [], "Estridor brusco mientras comía o jugaba.", "Desobstrucción y remisión."),
            D("ana_c", "Anafilaxia", "cant_miss", 1.3, [("alergia", 1.8, "Alérgeno"), ("erupcion", 1.4, "Urticaria")], [], "Estridor tras exposición.", "Adrenalina IM."),
            D("absceso_c", "Absceso retrofaríngeo", "cant_miss", 1.2, [("fiebre", 1.2, "Fiebre"), ("odinofagia", 1.2, "Odinofagia"), ("rigidez_nuca", 1.0, "Cuello rígido")], [], "Fiebre, dolor al tragar y tortícolis.", "Remisión."),
        ],
        red_flags=[RF("RF-CR-GRAVE", "Estridor en reposo, babeo o aspecto tóxico", ["estridor_reposo", "babeo", "cianosis", "aspecto_toxico"], "Vía aérea amenazada.", "No acostar ni deprimir la lengua; oxígeno y traslado.", "critica")],
        scales=[SC("ped_westley_croup", "Westley gradúa el crup. Opcional.", ["tos_perruna", "estridor"])],
        questions=["¿Hay tos perruna o el niño babea?", "¿El estridor está en reposo?", "¿Empezó de golpe?", "¿Está vacunado contra Hib?"],
        management={
            "now": ["Mantenga al niño en brazos del cuidador; no lo agite.", "Si es crup: corticoide. Si hay estridor en reposo, adrenalina nebulizada y observación por rebote.", "Si babea y luce tóxico, no mire la garganta."],
            "workup_basic": ["Estridor en reposo", "Tiraje", "SpO2", "Estado general"],
            "workup_lab": [],
            "workup_imaging": ["No de rutina en crup típico"],
            "refer": ["Remita estridor en reposo, hipoxemia, sospecha de epiglotitis o cuerpo extraño."],
            "level1": ["Primer nivel: dexametasona si está disponible y remisión si no mejora o hay alarma."],
            "level4": ["Cuarto nivel: vía aérea avanzada por personal experto si hay falla."],
        },
        sources=S("who_pocket", "nice_fever"),
    ))
    add(C(
        id="neumonia_pediatrica", label="Neumonía en niño",
        synonyms=["neumonia", "neumonía", "tos y fiebre con respiracion rapida", "pulmonia"],
        differentials=[
            D("nac_p", "Neumonía", "common", 3.2, [("tos", 1.2, "Tos"), ("fiebre", 1.4, "Fiebre"), ("taquipnea_nino", 1.8, "Respiración rápida"), ("tiraje", 1.4, "Tiraje")], [], "OMS: tos o dificultad para respirar con taquipnea o tiraje.", "Amoxicillin oral si no es grave; oxígeno si SpO2 < 90 % según OMS."),
            D("nac_g", "Neumonía grave", "cant_miss", 2.2, [("spo2_baja", 2.0, "SpO2 < 90 %"), ("quejido", 1.4, "Quejido"), ("cianosis", 1.8, "Cianosis"), ("incapaz_beber", 1.4, "No puede beber")], [], "Signos de neumonía grave OMS.", "Hospitalizar, oxígeno y antibiótico parenteral."),
            D("bronq_n", "Bronquiolitis", "common", 1.5, [("sibilancias", 1.4, "Sibilancias"), ("secrecion_nasal", 1.0, "Coriza")], [], "Lactante sibilante.", "Soporte."),
            D("asma_n", "Asma", "common", 1.3, [("sibilancias_recurrentes", 1.6, "Sibilancias recurrentes")], [], "Crisis sibilante.", "Broncodilatador."),
            D("derrame", "Derrame o empiema", "cant_miss", 1.2, [("fiebre", 1.0, "Fiebre persistente"), ("matidez", 1.2, "Matidez")], [], "Mala evolución o asimetría.", "Remisión para imagen."),
        ],
        red_flags=[RF("RF-NM-GRAVE", "Neumonía con hipoxemia, quejido o no puede beber", ["spo2_baja", "cianosis", "quejido", "incapaz_beber", "letargo"], "Neumonía grave.", "Oxígeno y remisión.", "critica")],
        scales=[],
        questions=["¿Cuántos meses tiene? La taquipnea OMS es ≥ 50/min de 2–11 meses y ≥ 40/min de 1–5 años.", "¿Puede beber?", "¿Hay tiraje o quejido?", "¿Cuál es la SpO2?"],
        management={
            "now": ["Cuente la FR un minuto, mida SpO2 y busque tiraje.", "OMS pocket book 2013: oxígeno si SpO2 < 90 %.", "Neumonía no grave: amoxicilina oral al menos 40 mg/kg/dosis cada 12 h; 5 días si hay tiraje según la revisión OMS, y 3–5 días si solo hay taquipnea según prevalencia de VIH. Confirmar con la guía local vigente."],
            "workup_basic": ["FR por edad", "SpO2", "Tiraje", "Capacidad de beber"],
            "workup_lab": ["No de rutina en neumonía no grave"],
            "workup_imaging": ["Radiografía si hay mala evolución, asimetría o duda"],
            "refer": ["Remita SpO2 < 90 %, cianosis, quejido, tiraje grave, no bebe o menor de 2 meses."],
            "level1": ["Primer nivel: amoxicilina si es neumonía no grave y el niño bebe; remisión si hay signo de gravedad."],
            "level4": ["Cuarto nivel: antibiótico parenteral, oxígeno y estudio de complicaciones."],
        },
        sources=S("who_pocket", "who_imci"),
    ))
    add(C(
        id="diarrea_pediatrica", label="Diarrea en niño",
        synonyms=["diarrea", "deposiciones liquidas", "popo liquido", "gastroenteritis", "disenteria"],
        differentials=[
            D("gea", "Gastroenteritis aguda", "common", 3.4, [("diarrea", 2.0, "Diarrea"), ("vomito", 1.0, "Vómito")], [("sangre_heces", 1.2, "Sangre"), ("defensa", 1.6, "Defensa")], "Diarrea aguda sin signos quirúrgicos.", "SRO de baja osmolaridad y zinc."),
            D("deshid", "Deshidratación", "cant_miss", 2.4, [("ojos_hundidos", 1.6, "Ojos hundidos"), ("mucosas_secas", 1.2, "Mucosas secas"), ("letargo", 1.6, "Letargo"), ("oliguria", 1.2, "Oliguria")], [], "Clasificar plan A, B o C.", "SRO o líquidos IV."),
            D("disenteria", "Diarrea con sangre / disentería", "cant_miss", 1.8, [("sangre_heces", 2.6, "Sangre en heces"), ("fiebre", 1.0, "Fiebre")], [], "Sangre visible: no es gastroenteritis simple.", "Valorar antibiótico según guía local; no antidiarreicos."),
            D("invag", "Invaginación intestinal", "cant_miss", 1.4, [("invaginacion", 2.4, "Dolor intermitente y letargo"), ("sangre_heces", 1.2, "Heces en jalea"), ("vomito", 1.0, "Vómito")], [], "Lactante con crisis de dolor y palidez.", "Remisión urgente."),
            D("shig", "Abdomen quirúrgico", "cant_miss", 1.2, [("defensa", 2.2, "Defensa"), ("dolor_abdominal_intenso", 1.4, "Dolor intenso")], [], "Diarrea no explica peritonismo.", "Cirugía."),
        ],
        red_flags=[RF("RF-DI-GRAVE", "Deshidratación grave, sangre en heces o letargo", ["letargo", "incapaz_beber", "sangre_heces", "ojos_hundidos", "deshidratacion"], "Deshidratación con riesgo de choque o infección invasora.", "Rehidratar y remitir.", "critica")],
        scales=[SC("ped_cds_deshidratacion", "CDS si tiene 1–36 meses. Opcional.", ["diarrea", "vomito"])],
        questions=["¿Cuántas deposiciones y desde cuándo?", "¿Hay sangre?", "¿Orina y puede beber?", "¿Cuál es el peso?"],
        management={
            "now": ["Clasifique hidratación.", "SRO de baja osmolaridad; continuar lactancia.", "OMS: zinc 20 mg/día por 10–14 días (10 mg si < 6 meses). ESPGHAN 2014 reserva el zinc a mayores de 6 meses en países donde la deficiencia es frecuente; en Colombia se sigue la recomendación OMS/AIEPI y se deja constancia de esa diferencia."],
            "workup_basic": ["Estado general", "Ojos, mucosas, pliegue", "Diuresis"],
            "workup_lab": ["Electrolitos si hay letargo o plan C", "Coprológico si hay sangre o diarrea prolongada"],
            "workup_imaging": ["Ecografía si se sospecha invaginación"],
            "refer": ["Remita plan C, choque, sangre con mal estado, vómito incoercible o sospecha quirúrgica."],
            "level1": ["Primer nivel: plan A o B, zinc, y remisión si no tolera la vía oral."],
            "level4": ["Cuarto nivel: plan C, electrolitos y estudio de complicaciones."],
        },
        sources=S("who_imci", "who_zinc", "espghan_age", "who_pocket"),
    ))
    add(C(
        id="desnutricion_aguda", label="Desnutrición o pérdida de peso",
        synonyms=["desnutricion", "desnutrición", "bajo peso", "muy delgado", "no sube de peso", "edema de pies"],
        differentials=[
            D("sam", "Desnutrición aguda grave", "cant_miss", 3.2, [("edema_nutricional", 2.6, "Edema bilateral"), ("muy_delgado", 2.0, "Emaciación"), ("muac_bajo", 1.6, "MUAC bajo")], [], "OMS 2023: edema, MUAC < 115 mm o peso/talla < −3 DE en 6–59 meses.", "Buscar complicaciones y remitir."),
            D("mam", "Desnutrición aguda moderada", "common", 2.2, [("perdida_peso", 1.4, "Pérdida de peso"), ("muy_delgado", 1.0, "Delgadez")], [("edema_nutricional", 2.0, "El edema clasifica como grave")], "MUAC 115–124 mm o peso/talla entre −3 y −2 DE, sin edema.", "Alimentación y control."),
            D("cronica", "Desnutrición crónica / talla baja", "common", 1.6, [("perdida_peso", 0.6, "Falla de medro")], [], "Talla baja para la edad.", "Curvas OMS y causa."),
            D("tb_d", "Tuberculosis u otra enfermedad crónica", "cant_miss", 1.3, [("tos", 1.0, "Tos prolongada"), ("sudoracion_nocturna", 1.4, "Sudoración"), ("contacto_tb", 1.6, "Contacto")], [], "Falla de medro con síntomas constitucionales.", "Estudio de TB."),
            D("cardiop_d", "Cardiopatía o enfermedad orgánica", "cant_miss", 1.2, [("soplo", 1.4, "Soplo"), ("fatiga_succion", 1.4, "Fatiga al comer")], [], "No sube de peso y se cansa.", "Remisión."),
        ],
        red_flags=[RF("RF-DN-SAM", "Desnutrición grave con edema, hipoglucemia o infección", ["edema_nutricional", "letargo", "hipotermia", "muy_delgado"], "La desnutrición grave complicada mata por hipoglucemia, hipotermia e infección.", "Calor, glucosa si hay hipoglucemia y remisión.", "critica")],
        scales=[SC("ped_muac_oms", "Clasificación OMS 2023. Opcional.", ["muy_delgado", "edema_nutricional", "perdida_peso"])],
        questions=["¿Cuál es el peso, la talla y el perímetro braquial?", "¿Hay edema en ambos pies?", "¿Come, tiene diarrea o tos prolongada?", "¿Las vacunas están al día?"],
        management={
            "now": ["Pese, mida talla y busque edema bilateral.", "Si hay SAM, busque hipoglucemia, hipotermia, deshidratación e infección.", "No dar de alta un SAM solo porque 'ya comió'."],
            "workup_basic": ["Peso, talla, MUAC", "Edema", "Apetito"],
            "workup_lab": ["Glucemia", "Hemoglobina si hay palidez", "Estudio de infección según clínica"],
            "workup_imaging": [],
            "refer": ["Remita SAM, edema, rechazo alimentario o complicación médica."],
            "level1": ["Primer nivel: clasificar, tratar hipoglucemia e hipotermia si aparecen, e iniciar remisión."],
            "level4": ["Cuarto nivel: estabilización hospitalaria de SAM complicada según protocolo OMS."],
        },
        sources=S("who_wasting", "who_imci", "hcpi"),
    ))
    add(C(
        id="convulsion_pediatrica", label="Convulsión en niño",
        synonyms=["convulsion", "convulsión", "convulsion febril", "ataque", "estatus epileptico"],
        differentials=[
            D("cfs", "Convulsión febril simple", "common", 3.0, [("convulsion_febril", 2.2, "Crisis con fiebre"), ("fiebre", 1.0, "Fiebre")], [("convulsion_focal", 1.8, "Focal"), ("convulsion_prolongada", 2.0, "Prolongada"), ("rigidez_nuca", 2.0, "Rigidez")], "Crisis generalizada < 15 min, única en 24 h, niño 6–60 meses que se recupera.", "AAP 2011: no punción, EEG ni imagen de rutina si es simple y no hay signos meníngeos."),
            D("cfc", "Convulsión febril compleja", "cant_miss", 2.0, [("convulsion_focal", 2.0, "Focal"), ("convulsion_prolongada", 2.2, "Prolongada o repetida")], [], "Requiere estudio y no se maneja como simple.", "Remisión."),
            D("mening_c", "Meningitis o encefalitis", "cant_miss", 1.8, [("rigidez_nuca", 2.2, "Rigidez"), ("petequias", 2.0, "Petequias"), ("letargo", 1.4, "Letargo"), ("fontanela", 1.6, "Fontanela")], [], "Crisis con fiebre y signos de SNC.", "Antibiótico y traslado."),
            D("hipo_c", "Hipoglucemia", "cant_miss", 1.6, [("hipoglucemia", 3.0, "Glucometría baja")], [], "Toda crisis: medir glucemia.", "Corregir de inmediato."),
            D("epi_c", "Epilepsia o crisis no provocada", "common", 1.5, [("convulsion", 0.8, "Crisis"), ("fiebre", 0.2, "Sin fiebre aleja la febril")], [], "Crisis sin fiebre.", "Valorar causa y remisión si es la primera."),
            D("estatus", "Estado epiléptico", "cant_miss", 1.7, [("convulsion_prolongada", 3.0, "Crisis ≥ 5 min o repetida sin recuperar")], [], "Emergencia.", "Benzodiacepina y vía aérea."),
        ],
        red_flags=[
            RF("RF-CV-EST", "Crisis activa o prolongada", ["convulsion_prolongada", "convulsion"], "Riesgo de estado epiléptico e hipoxia.", "Vía aérea, glucemia y benzodiacepina.", "critica"),
            RF("RF-CV-SNC", "Crisis con signos meníngeos o no recupera", ["rigidez_nuca", "petequias", "letargo"], "Posible infección del SNC.", "Traslado urgente.", "critica"),
        ],
        scales=[SC("ped_gcs", "Si no recupera la conciencia. Opcional.", ["letargo", "convulsion"])],
        questions=["¿Cuánto duró y fue de todo el cuerpo?", "¿Tenía fiebre?", "¿Ya se recuperó?", "¿Es la primera?", "¿Hubo trauma o tóxicos?"],
        management={
            "now": ["Si está convulsionando: vía aérea, oxígeno, glucemia y benzodiacepina según protocolo local.", "Si ya pasó y fue simple con fiebre: buscar foco y educar.", "No dar anticonvulsivante crónico después de una febril simple."],
            "workup_basic": ["Glucemia", "Temperatura", "Signos meníngeos", "Recuperación"],
            "workup_lab": ["Según edad y si la crisis fue compleja", "Punción solo si hay sospecha de meningitis"],
            "workup_imaging": ["No de rutina en febril simple"],
            "refer": ["Remita estado epiléptico, crisis compleja, menor de 6 meses, no recuperación o sospecha de infección del SNC."],
            "level1": ["Primer nivel: estabilizar, glucemia, primera benzodiacepina si sigue y traslado."],
            "level4": ["Cuarto nivel: segunda línea, vía aérea avanzada y estudio etiológico."],
        },
        sources=S("aap_fs", "pals", "nice_mening"),
    ))
    add(C(
        id="cetoacidosis_pediatrica", label="Cetoacidosis o hiperglucemia en niño",
        synonyms=["cetoacidosis", "diabetes debut", "azucar alta", "aliento a frutas", "mucha sed y orina mucho"],
        differentials=[
            D("cad", "Cetoacidosis diabética", "cant_miss", 3.6, [("hiperglucemia", 2.0, "Glucemia alta"), ("kussmaul", 2.2, "Respiración acidótica"), ("vomito", 1.2, "Vómito"), ("dolor_abdominal", 1.0, "Dolor abdominal"), ("poliuria", 1.2, "Poliuria")], [], "ISPAD: glucemia > 11 mmol/L (≈ 200 mg/dL), pH venoso < 7,3 o bicarbonato < 18 mmol/L, y cetonas.", "Líquidos antes que insulina; remisión."),
            D("debut", "Diabetes de inicio sin cetoacidosis", "common", 2.0, [("poliuria", 1.6, "Poliuria"), ("polidipsia", 1.6, "Polidipsia"), ("perdida_peso", 1.2, "Pérdida de peso")], [("kussmaul", 1.4, "Kussmaul")], "Poliuria y polidipsia con glucemia alta.", "Confirmar y remitir el mismo día."),
            D("gastro_cad", "Gastroenteritis", "common", 1.2, [("diarrea", 1.6, "Diarrea"), ("vomito", 0.8, "Vómito")], [("hiperglucemia", 1.6, "Hiperglucemia")], "La CAD se confunde con abdomen agudo o gastroenteritis.", "Glucometría en vómito y dolor abdominal."),
            D("sepsis_cad", "Sepsis", "cant_miss", 1.3, [("fiebre", 1.2, "Fiebre"), ("aspecto_toxico", 1.4, "Aspecto tóxico")], [], "La infección puede precipitar CAD.", "Buscar foco."),
        ],
        red_flags=[RF("RF-CAD", "Sospecha de cetoacidosis", ["kussmaul", "hiperglucemia", "alteracion_conciencia"], "Riesgo de edema cerebral y choque.", "Vía venosa, líquidos y traslado; no insulina en bolo.", "critica")],
        scales=[SC("ped_gcs", "Si hay compromiso de conciencia. Opcional.", ["letargo"])],
        questions=["¿Orina mucho y tiene mucha sed?", "¿Hay vómito, dolor de barriga o respiración rápida?", "¿Cuál es la glucometría?", "¿Está somnoliento?"],
        management={
            "now": ["Glucometría y, si puede, cetonas.", "ISPAD 2022: líquidos primero; bolo de 10–20 mL/kg de solución salina en 20–30 min si hay mala perfusión.", "Insulina 0,05–0,1 U/kg/h al menos 1 h después de iniciar líquidos, en un centro con experiencia.", "Vigilar cefalea, bradicardia o deterioro: posible edema cerebral."],
            "workup_basic": ["Glucometría", "Estado de conciencia", "Perfusión", "Respiración"],
            "workup_lab": ["Gases, electrolitos, cetonas", "Glucemia seriada"],
            "workup_imaging": [],
            "refer": ["Toda CAD se remite. En primer nivel no se inicia insulina si no hay capacidad de monitoreo."],
            "level1": ["Primer nivel: vía venosa, primer bolo si hay mala perfusión y traslado."],
            "level4": ["Cuarto nivel: protocolo ISPAD, potasio y vigilancia neurológica."],
        },
        sources=S("ispad_dka", "pals"),
    ))
    add(C(
        id="sepsis_pediatrica", label="Sepsis o niño grave con fiebre",
        synonyms=["sepsis", "choque septico", "nino grave con fiebre", "manchas que no blanquean", "meningococcemia"],
        differentials=[
            D("sepsis", "Sepsis / choque séptico", "cant_miss", 3.4, [("fiebre", 1.2, "Fiebre o hipotermia"), ("mala_perfusion", 2.0, "Mala perfusión"), ("letargo", 1.6, "Letargo"), ("petequias", 2.2, "Púrpura")], [], "Infección con mala perfusión o aspecto tóxico. Phoenix 2024 define sepsis con puntaje ≥ 2 si hay infección sospechada.", "Antibiótico en la primera hora si hay choque, oxígeno y líquidos según recurso."),
            D("mening_s", "Meningitis / meningococcemia", "cant_miss", 2.2, [("petequias", 2.4, "Petequias"), ("rigidez_nuca", 1.8, "Rigidez"), ("fiebre", 1.0, "Fiebre")], [], "Púrpura y fiebre.", "NICE NG240: antibiótico urgente."),
            D("dengue_s", "Dengue grave", "cant_miss", 1.5, [("dengue_contexto", 2.0, "Zona de dengue"), ("dolor_abdominal_intenso", 1.2, "Dolor abdominal"), ("mala_perfusion", 1.2, "Mala perfusión")], [], "Choque en fase crítica de dengue.", "Líquidos cuidadosos y remisión."),
            D("cardiogen", "Choque cardiogénico", "cant_miss", 1.2, [("hepatomegalia", 1.4, "Hepatomegalia"), ("soplo", 1.0, "Soplo")], [], "Mala perfusión con signos de falla cardíaca.", "No sobrecargar líquidos; remisión."),
        ],
        red_flags=[RF("RF-SEP", "Mala perfusión, púrpura o alteración de conciencia", ["mala_perfusion", "petequias", "letargo", "hipotension"], "Choque o infección invasora.", "ABC, oxígeno, acceso y traslado.", "critica")],
        scales=[SC("ped_phoenix", "Phoenix si hay datos de laboratorio y signos vitales. Opcional.", ["fiebre", "mala_perfusion"]), SC("ped_gcs", "Componente neurológico. Opcional.", ["letargo"])],
        questions=["¿Está frío, moteado o no responde?", "¿Hay manchas que no blanquean?", "¿Orina?", "¿Viene de zona de dengue?"],
        management={
            "now": ["ABC, oxígeno y acceso IV/IO.", "Surviving Sepsis 2020: antibiótico lo antes posible en choque.", "Si hay UCI: bolos de 10–20 mL/kg hasta 40–60 mL/kg en la primera hora, parar si hay sobrecarga. Sin UCI: no bolo si no hay hipotensión; si hay hipotensión, hasta 40 mL/kg con reevaluación. PALS 2025 cita evidencia limitada que no mostró diferencia entre 10 y 20 mL/kg como bolo inicial."],
            "workup_basic": ["Perfusión", "PA", "SpO2", "Conciencia", "Diuresis"],
            "workup_lab": ["Lactato, hemograma, cultivos si no retrasan el antibiótico"],
            "workup_imaging": [],
            "refer": ["Todo choque o púrpura se remite."],
            "level1": ["Primer nivel: oxígeno, primer antibiótico si está disponible y no retrasa el traslado, y remisión."],
            "level4": ["Cuarto nivel: reanimación, vasoactivos y foco."],
        },
        sources=S("ssc_peds", "phoenix", "pals", "nice_mening"),
    ))
    add(C(
        id="dengue_pediatrico", label="Dengue en niño",
        synonyms=["dengue", "sospecha de dengue", "fiebre y dolor de cuerpo en zona de dengue"],
        differentials=[
            D("dssa", "Dengue sin signos de alarma", "common", 3.0, [("fiebre", 1.2, "Fiebre"), ("dengue_contexto", 2.0, "Zona endémica"), ("mialgias", 1.0, "Mialgias"), ("dolor_retroocular", 1.2, "Dolor retroocular")], [("dolor_abdominal_intenso", 1.2, "Alarma"), ("vomito_persistente", 1.2, "Alarma")], "Fiebre de 2–7 días con dos o más: cefalea, dolor retroocular, mialgias, artralgias, exantema o leucopenia.", "Hidratación oral, acetaminofén, no AINE. Control diario en la fase crítica."),
            D("dcsa", "Dengue con signos de alarma", "cant_miss", 2.4, [("dolor_abdominal_intenso", 1.8, "Dolor abdominal"), ("vomito_persistente", 1.6, "Vómito persistente"), ("letargo", 1.4, "Letargo o irritabilidad"), ("sangrado_mucosas", 1.4, "Sangrado"), ("hepatomegalia", 1.2, "Hepatomegalia")], [], "Cualquier signo de alarma obliga a hospitalizar.", "Remisión."),
            D("dg", "Dengue grave", "cant_miss", 1.8, [("mala_perfusion", 2.0, "Choque"), ("sangrado_mucosas", 1.4, "Sangrado grave")], [], "Choque, sangrado grave o daño de órgano.", "Reanimación y UCI."),
            D("otra_f", "Otra infección febril", "common", 1.4, [("tos", 0.8, "Tos"), ("disuria", 0.8, "Disuria")], [], "Buscar foco alterno, sin bajar la guardia en zona endémica.", "AIEPI."),
        ],
        red_flags=[RF("RF-DEN-AL", "Signos de alarma de dengue", ["dolor_abdominal_intenso", "vomito_persistente", "sangrado_mucosas", "letargo", "mala_perfusion"], "INS 2024: dengue con signos de alarma o grave.", "Hospitalizar; no manejar en casa.", "critica")],
        scales=[],
        questions=["¿Vive o viajó a zona de dengue?", "¿En qué día de fiebre está?", "¿Hay dolor de barriga, vómito o sangrado?", "¿Orina?"],
        management={
            "now": ["Clasifique sin alarma, con alarma o grave según INS/OPS.", "Líquidos orales abundantes si no hay alarma.", "Acetaminofén; evitar ibuprofeno y aspirina.", "Menor de 5 años es grupo de riesgo."],
            "workup_basic": ["Día de enfermedad", "Signos de alarma", "Perfusión", "Diuresis"],
            "workup_lab": ["Hemograma con hematocrito y plaquetas si hay laboratorio"],
            "workup_imaging": [],
            "refer": ["Remita cualquier signo de alarma, menor que no tolera vía oral o sospecha de dengue grave."],
            "level1": ["Primer nivel: grupo sin alarma con buena vía oral y control en 24 h; el resto se remite."],
            "level4": ["Cuarto nivel: líquidos IV titulados y vigilancia de choque."],
        },
        sources=S("ins_dengue", "paho_dengue", "who_imci"),
    ))
    return
