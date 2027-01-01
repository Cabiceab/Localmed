"""Normalización de texto clínico en español: sinónimos, negaciones y hallazgos."""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from typing import Any

# Hallazgos canónicos -> frases en español (ya normalizadas sin tildes al buscar).
FINDING_LEXICON: dict[str, list[str]] = {
    "cefalea": ["cefalea", "dolor de cabeza", "dolor de caberza", "jaqueca", "migrana", "migraña", "cefalea intensa"],
    "vomito": ["vomito", "vomitos", "vomita", "emesis", "nauseas y vomito"],
    "nausea": ["nausea", "nauseas"],
    "fiebre": ["fiebre", "febril", "temperatura alta", "hipertermia", "escalofrios"],
    "rigidez_nuca": ["rigidez de nuca", "rigidez nucal", "meningismo", "rigidez de cuello"],
    "fotofobia": ["fotofobia", "molestia a la luz"],
    "fonofobia": ["fonofobia"],
    "inicio_thunderclap": ["peor dolor de su vida", "inicio subito", "en trueno", "thunderclap", "maximo en segundos", "cefalea en trueno"],
    "deficit_focal": ["hemiparesia", "hemiplejia", "afasia", "disartria", "debilidad de un lado", "deficit neurologico", "focalizacion", "asimetria facial", "debilidad facial"],
    "papiledema": ["papiledema", "edema de papila"],
    "trauma": ["trauma", "traumatismo", "golpe en la cabeza", "tce", "caida"],
    "anticoagulacion": ["anticoagul", "warfarina", "apixaban", "rivaroxaban", "dabigatran", "heparina"],
    "inmunosupresion": ["vih", "sida", "inmunosupres", "trasplante", "quimioterapia", "esteroides cronicos"],
    "embarazo": ["embarazo", "embarazada", "gestante", "gestacion", "puerperio", "posparto"],
    "cancer": ["cancer", "neoplasia", "tumor", "metastasis"],
    "peor_esfuerzo": ["con el esfuerzo", "al toser", "valsalva", "empeora al agacharse"],
    "cambio_patron": ["cambio de patron", "cefalea nueva", "nunca habia tenido"],
    "aura": ["aura", "escotomas", "fotopsias"],
    "unilateral": ["unilateral", "hemicraneal", "un lado de la cabeza"],
    "bilateral_opresiva": ["en banda", "opresiva", "casco", "tensional", "cefalea de tension", "dolor de cabeza de tension", "tension en la cabeza", "tension en la frente", "tension en la nuca"],
    "dolor_toracico": ["dolor toracico", "dolor de pecho", "dolor precordial", "opresion toracica", "retroesternal", "dolor en el pecho"],
    "dolor_opresivo": ["opresivo", "opresion", "peso en el pecho", "aprieta"],
    "irradiacion_brazo": ["brazo izquierdo", "mandibula", "cuello", "irradiado"],
    "diaforesis": ["diaforesis", "sudoracion", "sudor frio"],
    "disnea": ["disnea", "dificultad para respirar", "ahogo", "falta de aire", "disnea de reposo", "respiracion rapida", "respira rapido"],
    "ortopnea": ["ortopnea", "almohadas para dormir"],
    "dolor_pleuritico": ["pleuritico", "aumenta al respirar", "dolor al inspirar"],
    "hemoptisis": ["hemoptisis", "tos con sangre"],
    "tos": ["tos", "tosiendo"],
    "tos_productiva": ["tos productiva", "expectoracion", "esputo", "flema"],
    "sibilancias": ["sibilanc", "pitos", "silbido"],
    "estridor": ["estridor"],
    "tiraje": ["tiraje", "retracciones"],
    "cianosis": ["cianosis", "cianotico", "morado"],
    "dolor_abdominal": ["dolor abdominal", "dolor de panza", "dolor de estomago", "dolor de barriga"],
    "fid": ["fosa iliaca derecha", "fid", "cuadrante inferior derecho", "mcburney"],
    "fii": ["fosa iliaca izquierda", "fii", "cuadrante inferior izquierdo"],
    "hipocondrio_derecho": ["hipocondrio derecho", "cuadrante superior derecho"],
    "epigastrio": ["epigastrio", "epigastralgia", "boca del estomago"],
    "flanco": ["flanco", "fosa renal"],
    "migracion_fid": ["migro a fosa iliaca", "dolor periumbilical que"],
    "rebote": ["rebote", "blumberg", "irritacion peritoneal"],
    "defensa": ["defensa", "abdomen en tabla", "rigidez abdominal"],
    "diarrea": ["diarrea", "deposiciones liquidas", "deposiciones sueltas"],
    "estrenimiento": ["estrenimiento", "no deposita", "no ha obrado"],
    "ictericia": ["ictericia", "ojos amarillos", "piel amarilla", "icterico"],
    "hematemesis": ["hematemesis", "vomito con sangre", "vomito en cuncho"],
    "melena": ["melena", "heces negras", "deposiciones negras"],
    "hematoquecia": ["hematoquecia", "sangrado rectal", "sangre en las heces"],
    "disuria": ["disuria", "ardor al orinar", "dolor al orinar"],
    "polaquiuria": ["polaquiuria", "orina a cada rato", "frecuencia urinaria"],
    "hematuria": ["hematuria", "sangre en la orina"],
    "dolor_lumbar": ["dolor lumbar", "lumbago", "dolor de espalda baja", "dolor de cintura"],
    "irradiacion_pierna": ["ciatica", "se irradia a la pierna", "dolor irradiado a miembro inferior"],
    "anestesia_silla": ["anestesia en silla de montar", "incontinencia urinaria", "retencion urinaria"],
    "sincope": ["sincope", "desmayo", "perdida de conciencia", "se desmayo"],
    "palpitaciones": ["palpitaciones", "taquicardia percibida", "el corazon se acelera"],
    "mareo": ["mareo", "inestabilidad", "vertigo", "todo le da vueltas"],
    "vertigo": ["vertigo", "todo da vueltas", "sensacion de giro"],
    "alteracion_conciencia": ["confusion", "somnolencia", "estupor", "coma", "desorient", "alteracion de conciencia", "glasgow"],
    "convulsion": ["convulsion", "crisis convulsiva", "ataque", "estatus"],
    "debilidad": ["debilidad", "astenia", "no se puede mover", "paresia"],
    "edema": ["edema", "hinchazon", "hinchazon de piernas", "anasarca"],
    "edema_unilateral": ["edema unilateral", "una sola pierna hinchada", "pantorrilla hinchada"],
    "erupcion": ["erupcion", "rash", "brote", "exantema", "ronchas", "urticaria"],
    "petequias": ["petequias", "purpura", "manchas que no blanquean"],
    "dolor_articular": ["dolor articular", "artralgia", "artritis", "articulacion hinchada"],
    "odinofagia": ["odinofagia", "dolor de garganta", "dolor al tragar"],
    "otalgia": ["otalgia", "dolor de oido", "dolor de oído"],
    "ojo_rojo": ["ojo rojo", "ojo rojo", "conjuntivitis", "dolor ocular"],
    "vision_alterada": ["vision borrosa", "perdida visual", "ve menos", "halos"],
    "sangrado_vaginal": ["sangrado vaginal", "metrorragia", "sangrado genital"],
    "dolor_pelvico": ["dolor pelvico", "dolor en hipogastrio", "dolor de vientre bajo"],
    "flujo_vaginal": ["flujo vaginal", "leucorrea", "secrecion vaginal"],
    "hipertension": ["hipertension", "presion alta", "pa alta", "crisis hipertensiva"],
    "hiperglucemia": ["hiperglucemia", "azucar alta", "glucemia alta", "diabetes descompensada"],
    "poliuria": ["poliuria", "orina mucho"],
    "polidipsia": ["polidipsia", "mucha sed"],
    "anemia": ["anemia", "palidez", "hemoglobina baja"],
    "intoxicacion": ["intoxicacion", "envenenamiento", "sobredosis", "ingirio", "tomo pastillas", "organofosforado"],
    "mordedura": ["mordedura", "picadura", "ofidio", "serpiente"],
    "quemadura": ["quemadura"],
    "herida": ["herida", "arma blanca", "arma de fuego"],
    "deshidratacion": ["deshidrat", "ojos hundidos", "mucosas secas", "pliegue"],
    "rechazo_via_oral": ["no come", "rechazo de la via oral", "no recibe alimento"],
    "letargo": ["letargo", "decaido", "hipoactivo", "no responde"],
    "fontanela": ["fontanela abombada", "fontanela"],
    "ictericia_neonatal": ["ictericia neonatal", "bebe amarillo", "ictericia en recien nacido"],
    "oliguria": ["oliguria", "orina poco", "no orina"],
    "dolor_desgarrante": ["desgarrante", "desgarro", "dolor en la espalda desgarrante"],
    "asimetria_pulsos": ["asimetria de pulsos", "deficit de pulsos", "diferencia de presion entre brazos"],
    "tvp_signos": ["dolor de pantorrilla", "signo de homans", "edema de una pierna"],
    "viaje_inmovilidad": ["viaje largo", "inmoviliz", "postoperatorio", "reposo prolongado"],
    "tos_perruna": ["tos perruna", "crup"],
    "sibilancias_lactante": ["bronquiolitis"],
    "contacto_tb": ["contacto con tuberculosis", "tbc", "tuberculosis"],
    "sudoracion_nocturna": ["sudoracion nocturna", "sudores nocturnos"],
    "perdida_peso": ["perdida de peso", "bajo de peso"],
    "dengue_contexto": ["dengue", "zona endemica", "mosquito"],
    "dolor_retroocular": ["dolor retroocular", "dolor detras de los ojos"],
    "mialgias": ["mialgias", "dolor muscular", "dolor de cuerpo"],
    "exantema": ["exantema"],
    "rigidez_matutina": ["rigidez matutina"],
    "ojo_doloroso_halos": ["halos", "dolor ocular intenso", "pupila media dilatada"],
    "secrecion_nasal": ["rinorrea", "congestion nasal", "secrecion nasal"],
    "dolor_facial": ["dolor facial", "dolor en senos paranasales"],
    "exposicion_co": ["monoxido", "brasero", "calentador", "incendio", "gas"],
    "fosfenos": ["fosfenos", "ve luces"],
    "epigastralgia_embarazo": ["epigastralgia"],
    "movimientos_fetales": ["movimientos fetales", "no siente al bebe"],
    "liquido_amniotico": ["salida de liquido", "ruptura de membranas"],
    "contracciones": ["contracciones"],
    "prurito": ["prurito", "picazon", "rasquiña"],
    "odinofagia_exudado": ["placas", "exudado amigdalino"],
    "otalgia_otorrea": ["otorrea", "supuracion de oido"],
    "hipoacusia": ["hipoacusia", "oye menos"],
    "vertigo_posicional": ["al girar en la cama", "posicional"],
    "acufenos": ["acufenos", "zumbido"],
    "nistagmo": ["nistagmo"],
    "dolor_testicular": ["dolor testicular", "escroto"],
    "masa": ["masa", "tumoracion", "bulto"],
    "melena_o_anemia": ["palidez"],
    "tos_cronica": ["tos de mas de 3 semanas", "tos cronica"],
    "disfagia": ["disfagia", "dificultad para tragar"],
    "odinofagia_nino": [],
    "sibilancias_recurrentes": ["asma", "crisis asmatica"],
    "antecedente_epoc": ["epoc", "enfisema", "bronquitis cronica"],
    "antecedente_ic": ["insuficiencia cardiaca", "falla cardiaca", "cardiopatia"],
    "antecedente_diabetes": ["diabetes", "dm2", "dm1"],
    "antecedente_hta": ["hipertenso", "hta"],
    "tabaquismo": ["tabaquismo", "fuma", "cigarrillo"],
    "biomasa": ["humo de lena", "biomasa", "lena"],
    "alcohol": ["alcohol", "licor", "embriaguez"],
    "drogas": ["cocaina", "bazuco", "marihuana", "opioide", "heroina"],
    "viaje": ["viaje reciente", "regreso de"],
    "cirugia_reciente": ["cirugia reciente", "postoperatorio", "operado hace"],
    "inmovilizacion": ["yeso", "inmovilizacion", "cama"],
    "cancer_activo": ["quimioterapia", "cancer activo"],
    "vih": ["vih", "sida"],
    "corticoides": ["prednisolona", "corticoide"],
    "aines": ["ibuprofeno", "diclofenaco", "naproxeno", "aines"],
    "ieca": ["enalapril", "losartan"],
    "insulina": ["insulina"],
    "anticonceptivos": ["anticonceptiv", "aco"],
    "alergia": ["alergia", "anafilaxia"],
    "picadura": ["picadura", "abeja", "avispa"],
    "alimento_alergeno": ["mani", "marisco", "alergia alimentaria"],
    "hipotension": ["hipotension", "presion baja"],
    "taquicardia": ["taquicardia"],
    "bradicardia": ["bradicardia"],
    "hipoxia": ["hipoxemia", "saturacion baja", "spo2"],
    "crepitantes": ["crepitantes", "estertores", "rales"],
    "crepitantes_unilaterales": ["crepitantes unilaterales", "estertores en una base"],
    "crepitantes_bilaterales": ["crepitantes bilaterales", "estertores bibasales"],
    "soplo": ["soplo"],
    "ingurgitacion_yugular": ["ingurgitacion yugular"],
    "tercer_ruido": ["tercer ruido", "r3"],
    "murmullo_abolido": ["murmullo abolido", "silencio auscultatorio", "no ventila"],
    "timpanismo": ["timpanismo"],
    "matidez": ["matidez"],
    "dolor_ FID": [],
    "murphy": ["murphy"],
    "blumberg": ["blumberg"],
    "psoas": ["psoas"],
    "giordano": ["giordano", "puno percusion"],
    "rigidez_abdominal": ["abdomen en tabla"],
    "distension": ["distension abdominal", "abdomen distendido"],
    "rha_ausentes": ["ruidos ausentes", "silencio abdominal"],
    "hernia": ["hernia"],
    "masa_pulsatil": ["masa pulsatil", "aneurisma"],
    "sangrado_activo": ["sangrado activo", "hemorragia"],
    "shock": ["choque", "shock", "piel fria", "llenado capilar"],
    "oliguria_shock": ["oliguria"],
    "glasgow_bajo": ["glasgow"],
    "pupilas": ["anisocoria", "midriasis"],
    "convulsion_activa": ["convulsionando", "crisis activa"],
    "postictal": ["postictal", "despues de la crisis"],
    "rigidez": ["rigidez"],
    " Kernig": ["kernig", "brudzinski"],
    "kernig": ["kernig", "brudzinski"],
    "fotofobia_meningea": ["fotofobia"],
    "exantema_no_blanqueable": ["no blanquean"],
    "dolor_ocular_nauseas": ["dolor ocular"],
    "inyeccion_ciliar": ["inyeccion ciliar"],
    "secrecion_purulenta_ojo": ["secrecion purulenta"],
    "cuerpo_extrano": ["cuerpo extrano"],
    "trauma_ocular": ["trauma ocular"],
    "otalgia_nino": [],
    "irritabilidad": ["irritable", "llanto inconsolable"],
    "rechazo_alimento": ["no lacta", "rechazo del alimento"],
    "quejido": ["quejido"],
    "apnea": ["apnea", "pausas respiratorias"],
    "ictericia_primeras_24h": ["primeras 24 horas", "primer dia de vida"],
    "ictericia_palmas": ["palmas", "plantas"],
    "heces_acolicas": ["heces blancas", "acolicas"],
    "coluria": ["coluria", "orina oscura"],
    "sangrado_primer_trimestre": ["sangrado", "amenorrea"],
    "amenorrea": ["amenorrea", "atraso menstrual", "no le ha llegado"],
    "dolor_anexial": ["dolor anexial", "anexo"],
    "fiebre_posparto": ["fiebre posparto", "fiebre despues del parto"],
    "loquios_fetidos": ["loquios fetidos", "mal olor"],
    "sangrado_posparto": ["sangrado posparto", "hemorragia posparto"],
    "convulsion_embarazo": ["eclampsia"],
    "cefalea_embarazo": ["cefalea"],
    "edema_cara_manos": ["edema de cara", "edema de manos"],
    "proteinuria": ["proteinuria"],
    "dolor_hipocondrio_embarazo": ["dolor en hipocondrio"],
    "trabajo_parto": ["trabajo de parto"],
    "rpm": ["ruptura prematura"],
    "fiebre_nino": ["fiebre"],
    "exantema_nino": ["brotoe", "brotoe"],
    "tos_nino": ["tos"],
    "diarrea_nino": ["diarrea"],
    "vomito_nino": ["vomito"],
    "convulsion_fiebre": ["convulsion febril"],
    "rigidez_nino": ["rigidez de nuca"],
    "petequias_nino": ["petequias"],
    "dificultad_respirar_nino": ["dificultad respiratoria", "respira rapido"],
    "sibilancias_nino": ["sibilancias"],
    "estridor_nino": ["estridor"],
    "deshidratacion_nino": ["deshidratacion"],
    "letargo_nino": ["letargo", "decaido"],
    "fontanela_nino": ["fontanela"],
    "ictericia_nino": ["ictericia"],
    "dolor_abdominal_nino": ["dolor abdominal"],
    "cojera": ["cojera", "no camina", "claudicacion"],
    "trauma_nino": ["trauma", "caida"],
    "intoxicacion_nino": ["intoxicacion", "tomo"],
    "quemadura_nino": ["quemadura"],
    "ahogamiento": ["casi se ahoga", "inmersion"],
    "cuerpo_extrano_via_aerea": ["se atraganto", "cuerpo extrano", "atragantamiento"],
    "llanto_inconsolable": ["llanto inconsolable"],
    "rechazo_marcha": ["no quiere caminar"],
    "rash_nino": ["brote", "erupcion"],
    "odinofagia_nino2": ["dolor de garganta"],
    "otalgia_nino2": ["dolor de oido"],
    "ojo_rojo_nino": ["ojo rojo"],
    "cefalea_nino": ["dolor de cabeza", "cefalea"],
    "vomito_proyectil": ["vomito en proyectil"],
    "distension_nino": ["distension"],
    "sangre_heces_nino": ["sangre en las heces"],
    "palidez_nino": ["palidez"],
    "ictericia_nino2": ["amarillo"],
    "edema_nino": ["hinchazon"],
    "oliguria_nino": ["orina poco"],
    "convulsion_nino": ["convulsion"],
    "fiebre_neonato": ["fiebre"],
    "hipotermia": ["hipotermia", "temperatura baja"],
    "succion_debil": ["succion debil", "no succiona"],
    "quejido_neonato": ["quejido"],
    "cianosis_neonato": ["cianosis"],
    "ictericia_precoz": ["ictericia"],
    "onfalitis": ["ombligo rojo", "onfalitis"],
    "conjuntivitis_neonatal": ["ojo con pus"],
    "llanto_debil": ["llanto debil"],
    "hipotonia": ["hipotonia", "flacido"],
    "convulsion_neonato": ["convulsion"],
    "distension_neonato": ["distension abdominal"],
    "vomito_bilioso": ["vomito bilioso", "vomito verde"],
    "sangre_heces_neonato": ["sangre en heces"],
    "no_orina_24h": ["no ha orinado"],
    "no_depone": ["no ha depuesto", "no ha expulsado meconio"],
    "fiebre_mayor_38": ["fiebre"],
    "aspecto_toxico": ["aspecto toxico", "mal estado general", "toxemia"],
    "llenado_capilar": ["llenado capilar"],
    "pulsos_debiles": ["pulsos debiles"],
    "extremidades_frias": ["extremidades frias"],
    "moteado": ["piel moteada"],
    "oliguria_nino2": ["panales secos"],
    "panales_secos": ["panales secos"],
    "ojos_hundidos": ["ojos hundidos"],
    "mucosas_secas": ["mucosas secas"],
    "pliegue_lento": ["pliegue", "signo del pliegue"],
    "sed_intensa": ["mucha sed", "bebe con avidez"],
    "llanto_sin_lagrimas": ["llanto sin lagrimas"],
    "fontanela_hundida": ["fontanela hundida"],
    "irritable_nino": ["irritable"],
    "somnoliento_nino": ["somnoliento"],
    "incapaz_beber": ["no puede beber", "incapaz de beber"],
    "vomita_todo": ["vomita todo"],
    "sangre_heces": ["sangre en heces", "disenteria"],
    "moco_heces": ["moco"],
    "dolor_abdominal_intenso": ["dolor abdominal intenso"],
    "vomito_bilioso_nino": ["vomito bilioso"],
    "masa_abdominal": ["masa abdominal"],
    "hernia_incarcerada": ["hernia que no reduce"],
    "dolor_escrotal": ["dolor de testiculo", "escroto agudo"],
    "trauma_abdominal": ["trauma abdominal", "golpe en el abdomen"],
    "trauma_torax": ["trauma de torax"],
    "trauma_craneo": ["trauma de craneo", "golpe en la cabeza"],
    "politrauma": ["politrauma", "accidente"],
    "quemadura_extensa": ["quemadura extensa"],
    "electrocucion": ["electrocut", "descarga electrica"],
    "inmersion": ["inmersion", "ahogamiento"],
    "ahorcamiento": ["ahorcamiento"],
    "arma": ["arma de fuego", "herida por proyectil", "arma blanca"],
    "caida_altura": ["caida de altura"],
    "accidente_transito": ["accidente de transito", "atropello"],
    "intoxicacion_co": ["monoxido de carbono"],
    "intoxicacion_organofosforado": ["organofosforado", "plaguicida", "fumigante"],
    "intoxicacion_acetaminofen": ["acetaminofen", "paracetamol"],
    "intoxicacion_alcohol": ["intoxicacion alcoholica", "borrachera"],
    "intoxicacion_benzodiacepina": ["benzodiacepina", "clonazepam"],
    "intoxicacion_opioide": ["opioide", "morfina", "fentanilo", "heroina"],
    "mordedura_serpiente": ["serpiente", "ofidico", "mapana", "coral"],
    "picadura_alacran": ["alacran", "escorpion"],
    "arana": ["arana", "loxosceles"],
    "rabia_exposicion": ["mordedura de perro", "murcielago"],
    "alimentos_contaminados": ["intoxicacion alimentaria"],
    "hongos": ["hongos"],
    "plantas": ["planta toxica"],
    "cuerpo_extrano_oido": ["cuerpo extrano en oido"],
    "cuerpo_extrano_nariz": ["cuerpo extrano en nariz"],
    "cuerpo_extrano_ojo": ["cuerpo extrano ocular"],
    "cuerpo_extrano_esofago": ["se trago", "pila", "moneda"],
    "quemadura_via_aerea": ["quemadura facial", "hollin"],
    "inhalacion_humo": ["humo", "incendio"],
    "hipotermia_ambiental": ["hipotermia"],
    "golpe_calor": ["golpe de calor"],
    "altura": ["mal de altura", "soroche"],
    "buceo": ["buceo"],
    "electricidad": ["electricidad"],
    "radiacion": [],
    "quimico": ["quemadura quimica"],
    "acido": ["acido"],
    "alcali": ["soda", "alcali"],
    "ojo_quimico": ["salpicadura en el ojo"],
    "ingestion_caustico": ["tomo soda", "caustico", "limpiador"],
    "cuerpo_extrano_vaginal": [],
    "abuso": ["maltrato", "abuso"],
    "negligencia": ["negligencia"],
    "ideacion_suicida": ["quiere matarse", "ideacion suicida", "intento de suicidio"],
    "agitacion": ["agitado", "agresivo"],
    "psicosis": ["alucinaciones", "delirios"],
    "ansiedad": ["ansiedad", "ataque de panico"],
    "insomnio": ["insomnio"],
    "depresion": ["depresion", "tristeza"],
    "consumo_sustancias": ["consumo de sustancias"],
    "abstinencia": ["abstinencia", "delirium tremens"],
    "dolor_cronico": ["dolor cronico"],
    "fatiga": ["fatiga", "cansancio"],
    "perdida_peso_cronica": ["perdida de peso"],
    "sudoracion": ["sudoracion"],
    "adenopatias": ["ganglios", "adenopatias"],
    "hepatoesplenomegalia": ["higado grande", "bazo"],
    "sangrado_encias": ["sangrado de encias"],
    "equimosis": ["moretones", "equimosis"],
    "petequias_trombo": ["petequias"],
    "palidez_intensa": ["muy palido"],
    "ictericia_hemolitica": ["ictericia"],
    "orina_oscura": ["orina oscura", "coluria"],
    "dolor_oseo": ["dolor de huesos"],
    "fractura": ["fractura", "deformidad"],
    "luxacion": ["luxacion"],
    "esguince": ["esguince"],
    "herida_profunda": ["herida profunda"],
    "amputacion": ["amputacion"],
    "aplastamiento": ["aplastamiento"],
    "sindrome_compartimental": ["dolor desproporcionado", "compartimento"],
    "isquemia_miembro": ["miembro frio", "sin pulsos", "palidez de miembro"],
    "dolor_espalda_trauma": ["dolor de espalda despues de trauma"],
    "deficit_post_trauma": ["no mueve las piernas"],
    "priapismo": ["priapismo"],
    "retencion_orina": ["no puede orinar"],
    "hematuria_trauma": ["sangre en orina despues de trauma"],
    "dolor_cuello": ["dolor de cuello", "cervicalgia"],
    "rigidez_cuello_trauma": ["no puede mover el cuello"],
    "cefalea_post_trauma": ["dolor de cabeza despues del golpe"],
    "vomito_post_trauma": ["vomito despues del golpe"],
    "amnesia": ["no recuerda", "amnesia"],
    "perdida_conciencia_trauma": ["perdio el conocimiento"],
    "convulsion_post_trauma": ["convulsion despues del golpe"],
    "otorragia": ["sangre por el oido"],
    "rinorragia_lcr": ["liquido por la nariz"],
    "ojos_mapache": ["ojos de mapache"],
    "battle": ["signo de battle"],
    "anisocoria_trauma": ["pupilas desiguales"],
    "glasgow_trauma": ["glasgow"],
    "herida_penetrante": ["herida penetrante"],
    "evisceracion": ["evisceracion"],
    "neumotorax_abierto": ["herida soplante"],
    "volet": ["torax inestable", "volet"],
    "taponamiento": ["ingurgitacion yugular", "ruidos apagados"],
    "shock_trauma": ["choque"],
    "pelvis_inestable": ["pelvis inestable"],
    "femur": ["fractura de femur"],
    "sangrado_externo": ["sangrado externo"],
    "quemadura_cara": ["quemadura en la cara"],
    "quemadura_manos": ["quemadura en manos"],
    "quemadura_genital": ["quemadura genital"],
    "quemadura_circunferencial": ["quemadura circunferencial"],
    "inhalacion": ["inhalacion"],
    "electrico": ["quemadura electrica"],
    "quimica": ["quemadura quimica"],
    "solar": ["quemadura solar"],
    "escaldadura": ["escaldadura"],
    "nino_quemado": ["quemadura"],
    "sospecha_maltrato": ["versiones inconsistentes", "quemadura en guante"],
    "dolor_abdominal_trauma": ["dolor abdominal"],
    "cinturon": ["signo del cinturon"],
    "hematoma_pared": ["hematoma de pared"],
    "defensa_trauma": ["defensa"],
    "hipotension_trauma": ["hipotension"],
    "taquicardia_trauma": ["taquicardia"],
    "distension_trauma": ["distension"],
    "fractura_costal": ["dolor costal", "fractura costal"],
    "disnea_trauma": ["disnea"],
    "hipoxia_trauma": ["hipoxia"],
    "enfisema_subcutaneo": ["enfisema subcutaneo"],
    "desviacion_traquea": ["traquea desviada"],
    "ingurgitacion_trauma": ["ingurgitacion"],
    "ruidos_apagados": ["ruidos cardiacos apagados"],
    "pulso_paradojico": ["pulso paradojico"],
    "shock_obstructivo": ["choque"],
    "trauma_penetrante_torax": ["herida de torax"],
    "trauma_penetrante_abdomen": ["herida de abdomen"],
    "evisceracion_trauma": ["evisceracion"],
    "hematuria_trauma2": ["hematuria"],
    "dolor_pelvico_trauma": ["dolor pelvico"],
    "inestabilidad_pelvis": ["pelvis"],
    "sangrado_uretral": ["sangre en meato"],
    "priapismo_trauma": ["priapismo"],
    "deficit_neuro_trauma": ["no mueve"],
    "nivel_sensitivo": ["nivel sensitivo"],
    "shock_neurogenico": ["bradicardia e hipotension"],
    "dolor_raquis": ["dolor de columna"],
    "deformidad_raquis": ["deformidad de columna"],
    "inmovilizacion_indicada": ["trauma de alta energia"],
    "casco": ["accidente en moto"],
    "cinturon_seguridad": ["cinturon"],
    "eyeccion": ["salio expulsado"],
    "muerte_otro_ocupante": ["murio un acompanante"],
    "volcamiento": ["volcamiento"],
    "atropello_nino": ["atropello"],
    "caida_nino": ["se cayo"],
    "ahogamiento_nino": ["se metio a la piscina"],
    "quemadura_nino2": ["se quemo"],
    "intoxicacion_nino2": ["se tomo"],
    "cuerpo_extrano_nino": ["se metio"],
    "maltrato_nino": ["golpe"],
    "llanto_nino": ["llora mucho"],
    "fiebre_lactante": ["fiebre"],
    "rechazo_pecho": ["no quiere el pecho"],
    "ictericia_lactante": ["amarillo"],
    "vomito_lactante": ["vomita"],
    "diarrea_lactante": ["diarrea"],
    "tos_lactante": ["tos"],
    "dificultad_lactante": ["respira mal"],
    "convulsion_lactante": ["convulsion"],
    "letargo_lactante": ["no despierta"],
    "rash_lactante": ["brote"],
    "llanto_lactante": ["llanto"],
    "trauma_lactante": ["se cayo de la cama"],
    "fiebre_preescolar": ["fiebre"],
    "dolor_abdominal_preescolar": ["dolor de barriga"],
    "cojera_preescolar": ["cojea"],
    "odinofagia_preescolar": ["le duele la garganta"],
    "otalgia_preescolar": ["le duele el oido"],
    "cefalea_preescolar": ["le duele la cabeza"],
    "rash_preescolar": ["brote"],
    "vomito_preescolar": ["vomita"],
    "diarrea_preescolar": ["diarrea"],
    "tos_preescolar": ["tos"],
    "disnea_preescolar": ["le falta el aire"],
    "convulsion_preescolar": ["convulsion"],
    "trauma_preescolar": ["se cayo"],
    "intoxicacion_preescolar": ["se tomo el jarabe"],
    "cuerpo_extrano_preescolar": ["se atraganto con un mani"],
    "dolor_articular_nino": ["le duele una rodilla"],
    "edema_articular_nino": ["rodilla hinchada"],
    "fiebre_artritis": ["fiebre y articulacion"],
    "purpura_nino": ["manchas"],
    "palidez_nino2": ["palido"],
    "ictericia_escolar": ["amarillo"],
    "adenopatias_nino": ["ganglios"],
    "fatiga_nino": ["cansado"],
    "perdida_peso_nino": ["bajo de peso"],
    "poliuria_nino": ["orina mucho"],
    "enuresis": ["se orina en la cama"],
    "disuria_nino": ["le arde al orinar"],
    "hematuria_nino": ["orina con sangre"],
    "edema_palpebral": ["parpados hinchados"],
    "oliguria_escolar": ["orina poco"],
    "cefalea_escolar": ["dolor de cabeza"],
    "vomito_escolar": ["vomito"],
    "dolor_abdominal_escolar": ["dolor abdominal"],
    "fiebre_escolar": ["fiebre"],
    "tos_escolar": ["tos"],
    "odinofagia_escolar": ["dolor de garganta"],
    "otalgia_escolar": ["dolor de oido"],
    "rash_escolar": ["brote"],
    "dolor_articular_escolar": ["dolor articular"],
    "trauma_escolar": ["trauma"],
    "cefalea_adolescente": ["dolor de cabeza"],
    "dolor_abdominal_adolescente": ["dolor abdominal"],
    "dismenorrea": ["dolor menstrual", "colico menstrual"],
    "amenorrea_adolescente": ["no le llega el periodo"],
    "sangrado_adolescente": ["sangrado vaginal"],
    "flujo_adolescente": ["flujo"],
    "dolor_pelvico_adolescente": ["dolor pelvico"],
    "sospecha_embarazo": ["cree que esta embarazada"],
    "its": ["secrecion", "ulcera genital"],
    "ulcera_genital": ["ulcera genital", "llaga"],
    "dolor_testicular_adolescente": ["dolor testicular"],
    "trauma_adolescente": ["trauma"],
    "intoxicacion_adolescente": ["intento de suicidio", "tomo pastillas"],
    "ideacion_adolescente": ["se quiere morir"],
    "consumo_adolescente": ["consume"],
    "trastorno_alimentario": ["no come", "vomito autoinducido"],
    "acne": ["acne"],
    "cefalea_tensional_ado": ["dolor de cabeza por estres"],
    "migrana_ado": ["migrana"],
    "sincope_ado": ["desmayo"],
    "dolor_toracico_ado": ["dolor de pecho"],
    "palpitaciones_ado": ["palpitaciones"],
    "disnea_ado": ["disnea"],
    "asma_ado": ["asma"],
    "tos_ado": ["tos"],
    "fiebre_ado": ["fiebre"],
    "odinofagia_ado": ["dolor de garganta"],
    "dolor_abdominal_fid_ado": ["dolor en fosa iliaca"],
    "trauma_ado": ["trauma"],
    "quemadura_ado": ["quemadura"],
    "ojo_rojo_ado": ["ojo rojo"],
    "otalgia_ado": ["dolor de oido"],
    "rash_ado": ["brote"],
    "dolor_articular_ado": ["dolor articular"],
    "lumbalgia_ado": ["dolor de espalda"],
    "cefalea_post_trauma_ado": ["dolor de cabeza despues de golpe"],
    "convulsion_ado": ["convulsion"],
    "alteracion_ado": ["confusion"],
    "debilidad_ado": ["debilidad"],
    "edema_ado": ["hinchazon"],
    "ictericia_ado": ["ictericia"],
    "sangrado_digestivo_ado": ["sangrado"],
    "anemia_ado": ["anemia"],
    "hipertension_ado": ["presion alta"],
    "hiperglucemia_ado": ["azucar alta"],
    "obesidad": ["obesidad"],
    "talla_baja": ["talla baja"],
    "pubertad": ["pubertad"],
    "retraso_desarrollo": ["no habla", "no camina"],
    "vacunas_incompletas": ["vacunas incompletas", "no esta vacunado"],
    "contacto_enfermo": ["contacto con enfermo"],
    "guarderia": ["guarderia"],
    "hacinamiento": ["hacinamiento"],
    "agua_no_potable": ["agua no potable"],
    "zona_rural": ["zona rural"],
    "viaje_endemico": ["viaje a zona endemica"],
    "leptospira": ["inundacion", "ratas", "leptospira"],
    "malaria_zona": ["malaria", "paludismo", "zona de malaria"],
    "chagas": ["chagas"],
    "leishmaniasis": ["leishmaniasis", "ulcera de monte"],
    "accidente_ofidico": ["mordedura de serpiente"],
    "alacranismo": ["picadura de alacran"],
    "dengue_alarma": ["dolor abdominal intenso", "vomito persistente", "sangrado de mucosas"],
    "exantema_dengue": ["exantema"],
    "prueba_torniquete": ["torniquete"],
    "hepatomegalia_dengue": ["hepatomegalia"],
    "derrame_dengue": ["derrame"],
    "choque_dengue": ["choque"],
    "malaria_fiebre": ["fiebre en picos", "escalofrios intensos"],
    "ictericia_malaria": ["ictericia"],
    "alteracion_malaria": ["confusion"],
    "orina_oscura_malaria": ["orina oscura"],
    "anemia_malaria": ["anemia"],
    "embarazo_malaria": ["embarazo"],
    "nino_malaria": ["fiebre"],
    "tb_tos": ["tos de mas de 15 dias", "tos cronica"],
    "tb_fiebre": ["fiebre vespertina"],
    "tb_sudor": ["sudoracion nocturna"],
    "tb_peso": ["perdida de peso"],
    "tb_hemoptisis": ["hemoptisis"],
    "tb_contacto": ["contacto"],
    "tb_vih": ["vih"],
    "tb_nino": ["tos persistente"],
    "neumonia_nino": ["respiracion rapida", "tiraje"],
    "bronquiolitis_nino": ["sibilancias", "primer episodio"],
    "crup_nino": ["tos perruna", "estridor"],
    "asma_nino": ["asma", "sibilancias recurrentes"],
    "cuerpo_extrano_nino2": ["inicio subito de tos", "atragantamiento"],
    "neumotorax_nino": ["dolor toracico subito"],
    "cardiopatia_nino": ["soplo", "cianosis", "fatiga al comer"],
    "insuficiencia_cardiaca_nino": ["fatiga al alimentarse", "sudoracion al comer"],
    "miocarditis_nino": ["dolor toracico", "fiebre"],
    "tep_nino": ["disnea subita"],
    "anafilaxia_nino": ["ronchas", "dificultad para respirar", "hinchazon de labios"],
    "epiglotitis": ["babeo", "posicion de tripode", "no quiere acostar"],
    "traqueitis": ["fiebre alta", "aspecto toxico", "estridor"],
    "absceso_retrofaringeo": ["torticolis", "voz gangosa"],
    "cuerpo_extrano_esofago_nino": ["babeo", "no traga"],
    "ingestion_pila": ["se trago una pila"],
    "ingestion_iman": ["se trago imanes"],
    "dolor_abdominal_quirurgico_nino": ["dolor abdominal", "no camina", "vomito"],
    "invaginacion": ["dolor en crisis", "heces en jalea de grosella", "letargo"],
    "apendicitis_nino": ["dolor en fosa iliaca derecha", "fiebre", "vomito"],
    "obstruccion_nino": ["vomito bilioso", "distension", "no depone"],
    "hernia_nino": ["hernia"],
    "torsion_testicular": ["dolor testicular subito", "nauseas"],
    "escroto_agudo": ["escroto hinchado"],
    "trauma_abdominal_nino": ["golpe en la barriga"],
    "maltrato_abdominal": ["trauma abdominal sin explicacion"],
    "deshidratacion_grave": ["letargo", "ojos muy hundidos", "pliegue muy lento", "no puede beber"],
    "choque_nino": ["llenado capilar lento", "extremidades frias", "pulsos debiles"],
    "sepsis_nino": ["fiebre", "aspecto toxico", "llenado capilar"],
    "meningitis_nino": ["fiebre", "rigidez de nuca", "petequias", "fontanela"],
    "encefalitis_nino": ["fiebre", "alteracion de conciencia", "convulsion"],
    "convulsion_febril_simple": ["convulsion", "fiebre", "generalizada", "menos de 15 minutos"],
    "estatus_nino": ["convulsion de mas de 5 minutos", "convulsion activa"],
    "hipoglucemia_nino": ["glucometria baja", "sudoracion", "alteracion"],
    "cetoacidosis_nino": ["poliuria", "polidipsia", "vomito", "respiracion de kussmaul"],
    "intoxicacion_nino3": ["ingestion"],
    "trauma_craneo_nino": ["golpe en la cabeza"],
    "maltrato_nino2": ["lesiones en diferente evolucion"],
    "quemadura_nino3": ["quemadura"],
    "ahogamiento_nino2": ["inmersion"],
    "electrocucion_nino": ["descarga"],
    "mordedura_nino": ["mordedura"],
    "picadura_nino": ["picadura"],
    "cuerpo_extrano_oido_nino": ["se metio algo en el oido"],
    "cuerpo_extrano_nariz_nino": ["se metio algo en la nariz"],
    "ojo_rojo_nino2": ["ojo rojo"],
    "trauma_ocular_nino": ["golpe en el ojo"],
    "celulitis_orbitaria": ["ojo hinchado", "fiebre", "no mueve el ojo"],
    "mastoiditis": ["dolor detras del oido", "pabellon desplazado"],
    "adenitis": ["ganglio grande", "fiebre"],
    "absceso": ["absceso", "fluctuacion"],
    "celulitis": ["celulitis", "eritema", "calor"],
    "fascitis": ["dolor desproporcionado", "ampollas", "necrosis"],
    "erisipela": ["placa eritematosa", "bordes netos"],
    "impétigo": ["impetigo", "costras mielicericas"],
    "escabiosis": ["escabiosis", "surcos", "prurito nocturno"],
    "varicela": ["varicela", "vesiculas"],
    "sarampion": ["sarampion", "koplik"],
    "rubeola": [],
    "exantema_subito": ["fiebre que cede y aparece brotoe"],
    "mano_pie_boca": ["vesiculas en manos pies y boca"],
    "escarlatina": ["lengua en fresa", "exantema aspero"],
    "kawasaki": ["fiebre de 5 dias", "conjuntivitis", "labios fisurados", "exantema"],
    "purpura_henoch": ["purpura en piernas", "dolor abdominal", "artritis"],
    "pt_i": ["petequias", "equimosis", "sangrado"],
    "leucemia_sospecha": ["palidez", "fiebre", "dolor oseo", "sangrado"],
    "anemia_nino": ["palidez", "fatiga"],
    "ictericia_nino_mayor": ["ictericia"],
    "hepatitis_nino": ["ictericia", "coluria", "dolor abdominal"],
    "itu_nino": ["fiebre", "disuria", "orina fetida"],
    "pielonefritis_nino": ["fiebre", "dolor lumbar", "vomito"],
    "glomerulonefritis": ["orina color coca cola", "edema", "hipertension"],
    "sindrome_nefrotico": ["edema", "orina espumosa"],
    "dolor_abdominal_funcional": ["dolor abdominal recurrente"],
    "estrenimiento_nino": ["estrenimiento", "dolor al deponer"],
    "parasitosis": ["parasitos", "prurito anal"],
    "reflujo_lactante": ["regurgitacion"],
    "estenosis_pilorica": ["vomito en proyectil", "lactante de 3 semanas"],
    "alergia_proteina_leche": ["sangre en heces", "lactante"],
    "diarrea_cronica": ["diarrea de mas de 14 dias"],
    "desnutricion": ["bajo peso", "edema", "desnutricion"],
    "obesidad_nino": ["obesidad"],
    "talla_baja_nino": ["talla baja"],
    "pubertad_precoz": ["desarrollo mamario precoz"],
    "criptorquidia": ["testiculo no descendido"],
    "fimosis": [],
    "balanitis": ["glande inflamado"],
    "vulvovaginitis": ["flujo", "prurito genital"],
    "abuso_sospecha": ["flujo", "sangrado", "relato"],
    "enuresis_nino": ["enuresis"],
    "itu_recurrente": ["infecciones urinarias"],
    "cefalea_recurrente_nino": ["dolores de cabeza"],
    "migrana_nino": ["migrana"],
    "epilepsia_nino": ["crisis", "epilepsia"],
    "tdah": ["inatencion", "hiperactividad"],
    "tea": ["no mira a los ojos", "no habla"],
    "retraso_lenguaje": ["no habla"],
    "retraso_motor": ["no camina"],
    "hipotonia_nino": ["flacido"],
    "soplo_nino": ["soplo"],
    "cianosis_nino": ["cianosis"],
    "fatiga_comer": ["se cansa al comer"],
    "sudor_comer": ["suda al comer"],
    "taquipnea_nino": ["respira rapido"],
    "hepatomegalia_nino": ["higado grande"],
    "edema_nino2": ["hinchazon"],
    "hipertension_nino": ["presion alta"],
    "dolor_toracico_nino": ["dolor de pecho"],
    "sincope_nino": ["desmayo"],
    "palpitaciones_nino": ["palpitaciones"],
    "soplo_fiebre": ["soplo", "fiebre"],
    "artritis_nino": ["articulacion hinchada", "no apoya"],
    "osteomielitis": ["dolor oseo", "fiebre", "no apoya"],
    "artritis_septica": ["articulacion caliente", "fiebre", "no mueve"],
    "sinovitis_transitoria": ["cojera", "despues de un virus"],
    "perthes": ["cojera cronica"],
    "epifisiolisis": ["adolescente", "cojera", "dolor de cadera"],
    "fractura_nino": ["trauma", "deformidad", "no apoya"],
    "pronacion_dolorosa": ["no usa el brazo", "jalon"],
    "trauma_codo": ["golpe en el codo"],
    "quemadura_nino4": ["quemadura"],
    "herida_nino": ["herida"],
    "mordedura_perro_nino": ["mordedura de perro"],
    "cuerpo_extrano_piel": ["espina"],
    "picadura_nino2": ["picadura"],
    "reaccion_vacuna": ["fiebre despues de vacuna"],
    "llanto_excesivo": ["llora mucho"],
    "colico_lactante": ["colico"],
    "reflujo": ["regurgita"],
    "estrenimiento_lactante": ["no depone"],
    "diarrea_lactante2": ["diarrea"],
    "vomito_lactante2": ["vomito"],
    "fiebre_menor_3m": ["fiebre"],
    "hipotermia_neonato": ["frio"],
    "ictericia_menor_24h": ["ictericia el primer dia"],
    "ictericia_prolongada": ["ictericia de mas de 2 semanas"],
    "onfalitis_neonato": ["ombligo"],
    "conjuntivitis_neonato": ["ojo"],
    "candidiasis_oral": ["placas blancas en boca"],
    "dermatitis_panal": ["panalitis"],
    "costra_lactea": ["costra lactea"],
    "hernia_umbilical": ["ombligo saltado"],
    "hidrocele": ["escroto grande"],
    "hernia_inguinal_nino": ["bulto en la ingle"],
    "fimosis_nino": ["no retrae el prepucio"],
    "sinequia": [],
    "flujo_nina": ["flujo"],
    "cuerpo_extrano_vagina": ["flujo maloliente"],
    "abuso_nina": ["sangrado", "flujo"],
    "dolor_abdominal_nina": ["dolor abdominal"],
    "itu_nina": ["disuria"],
    "vulvovaginitis_nina": ["prurito", "flujo"],
    "oxiuros": ["prurito anal nocturno"],
    "parasitosis_nino": ["parasitos"],
    "anemia_ferropriva": ["palidez", "dieta pobre"],
    "pica": ["come tierra"],
    "geofagia": ["come tierra"],
    "retraso_crecimiento": ["no crece"],
    "obesidad_escolar": ["sobrepeso"],
    "hipertension_escolar": ["presion"],
    "diabetes_nino": ["mucha sed", "orina mucho", "bajo de peso"],
    "hipotiroidismo_nino": ["cansancio", "estrenimiento", "talla baja"],
    "hipertiroidismo_nino": ["nervioso", "bajo de peso", "taquicardia"],
    "pubertad_retrasada": ["no desarrolla"],
    "ginecomastia": ["aumento mamario"],
    "acne_ado": ["acne"],
    "dismenorrea_ado": ["colicos"],
    "sangrado_abundante_ado": ["sangrado abundante"],
    "anemia_ado2": ["palidez"],
    "cefalea_ado2": ["dolor de cabeza"],
    "dolor_espalda_ado": ["dolor de espalda"],
    "escoliosis": ["escoliosis"],
    "dolor_rodilla_ado": ["dolor de rodilla"],
    "osgood": ["dolor en tuberosidad tibial"],
    "esguince_ado": ["esguince"],
    "trauma_deporte": ["trauma deportivo"],
    "conmocion": ["golpe en la cabeza", "confusion"],
    "consumo_ado2": ["consume"],
    "ideacion_ado2": ["ideacion"],
    "cutting": ["se corta"],
    "trastorno_alimentario_ado": ["vomito", "no come"],
    "embarazo_ado": ["atraso", "nauseas"],
    "its_ado": ["flujo", "disuria", "ulcera"],
    "dolor_pelvico_ado": ["dolor pelvico"],
    "dismenorrea_intensa": ["dolor menstrual intenso"],
    "sangrado_intermenstrual": ["sangrado entre periodos"],
    "amenorrea_ado2": ["no menstrua"],
    "galactorrea": ["secrecion de leche"],
    "hirsutismo": ["vello excesivo"],
    "acne_severo": ["acne severo"],
    "obesidad_ado": ["obesidad"],
    "hipertension_ado2": ["presion alta"],
    "diabetes_ado": ["diabetes"],
    "asma_ado2": ["asma"],
    "rinitis": ["rinitis", "estornudos"],
    "sinusitis": ["dolor facial", "congestion"],
    "otitis": ["dolor de oido"],
    "faringitis": ["dolor de garganta"],
    "amigdalitis": ["placas"],
    "mononucleosis": ["fiebre", "odinofagia", "adenopatias", "fatiga"],
    "absceso_periamigdalino": ["voz de papa caliente", "trismus", "desviacion de uvula"],
    "epiglotitis_ado": ["babeo", "dificultad para tragar"],
    "cuerpo_extrano_faringe": ["espina de pescado"],
    "trauma_dental": ["golpe en los dientes"],
    "absceso_dental": ["dolor de muela", "hinchazon"],
    "celulitis_facial": ["hinchazon de cara"],
    "sinusitis_complicada": ["edema palpebral", "fiebre", "cefalea"],
    "mastoiditis_ado": ["dolor mastoideo"],
    "otitis_externa": ["dolor al mover el pabellon"],
    "cuerpo_extrano_oido_ado": ["cuerpo extrano"],
    "vertigo_ado": ["vertigo"],
    "hipoacusia_ado": ["oye menos"],
    "tinnitus_ado": ["zumbido"],
    "ojo_rojo_ado2": ["ojo rojo"],
    "conjuntivitis_ado": ["ojo rojo", "lagrimeo", "secrecion"],
    "queratitis": ["dolor ocular", "fotofobia", "ojo rojo"],
    "uveitis": ["dolor", "fotofobia", "vision borrosa"],
    "glaucoma_agudo": ["dolor ocular intenso", "halos", "nauseas", "ojo rojo"],
    "trauma_ocular_ado": ["golpe en el ojo"],
    "cuerpo_extrano_ocular_ado": ["cuerpo extrano"],
    "quemadura_ocular": ["salpicadura"],
    "perdida_visual_subita": ["dejo de ver", "perdida visual subita"],
    "diplopia": ["ve doble"],
    "ptosis": ["parpado caido"],
    "anisocoria_ado": ["pupilas desiguales"],
    "cefalea_ado3": ["dolor de cabeza"],
    "migrana_ado2": ["migrana"],
    "cefalea_tensional_ado2": ["cefalea tensional"],
    "sinusitis_ado": ["sinusitis"],
    "meningitis_ado": ["cefalea", "fiebre", "rigidez"],
    "hsa_ado": ["peor dolor de cabeza"],
    "tumor_ado": ["cefalea progresiva", "vomito matutino"],
    "hipertension_endo_ado": ["cefalea", "vision"],
    "trauma_ado2": ["trauma"],
    "intoxicacion_ado2": ["intoxicacion"],
    "monoxido_ado": ["brasero", "calentador"],
    "depresion_ado": ["tristeza"],
    "ansiedad_ado": ["ansiedad"],
    "panico_ado": ["ataque de panico"],
    "psicosis_ado": ["alucinaciones"],
    "consumo_ado3": ["consumo"],
    "suicidio_ado": ["intento de suicidio"],
    "abuso_ado": ["abuso"],
    "violencia": ["violencia", "agresion"],
    "violencia_sexual": ["violencia sexual", "violacion"],
    "violencia_intrafamiliar": ["maltrato", "violencia intrafamiliar"],
    "negligencia_ado": ["negligencia"],
    "calle": ["habitante de calle"],
    "migrante": ["migrante"],
    "desplazamiento": ["desplazado"],
    "conflicto": ["conflicto armado"],
    "mina": ["mina antipersonal"],
    "arma_ado": ["herida por arma"],
    "accidente_ado": ["accidente"],
    "ahogamiento_ado": ["ahogamiento"],
    "quemadura_ado2": ["quemadura"],
    "electrocucion_ado": ["electrocucion"],
    "intoxicacion_ado3": ["intoxicacion"],
    "ofidio_ado": ["serpiente"],
    "alacran_ado": ["alacran"],
    "rabia_ado": ["mordedura"],
    "dengue_ado": ["dengue"],
    "malaria_ado": ["malaria"],
    "leptospira_ado": ["leptospirosis"],
    "covid_like": ["fiebre", "tos", "anosmia", "contacto"],
    "influenza_like": ["fiebre", "mialgias", "tos", "cefalea"],
    "covid": ["covid", "anosmia", "ageusia"],
    "influenza": ["influenza", "gripe"],
    "covid_disnea": ["disnea", "fiebre"],
    "hipoxia_silente": ["saturacion baja", "poca disnea"],
    "anosmia": ["no huele", "anosmia"],
    "ageusia": ["no siente sabor", "ageusia"],
    "contacto_covid": ["contacto con covid"],
    "vacuna_covid": ["vacuna"],
    "viaje_covid": [],
    "inmunosupresion_covid": ["inmunosupresion"],
    "embarazo_covid": ["embarazo"],
    "obesidad_covid": ["obesidad"],
    "edad_mayor_covid": [],
    "comorbilidad_covid": ["diabetes", "hta", "epoc"],
    "disnea_progresiva_covid": ["disnea progresiva"],
    "dolor_toracico_covid": ["dolor toracico"],
    "confusion_covid": ["confusion"],
    "cianosis_covid": ["cianosis"],
    "spo2_baja_covid": ["saturacion"],
    "fiebre_persistente_covid": ["fiebre persistente"],
    "tos_persistente": ["tos persistente"],
    "fatiga_post": ["fatiga"],
    "dolor_toracico_post": ["dolor de pecho"],
    "disnea_post": ["disnea"],
    "palpitaciones_post": ["palpitaciones"],
    "niebla_mental": ["niebla mental", "no se concentra"],
    "anosmia_persistente": ["no huele"],
    "caida_cabello": ["se le cae el pelo"],
    "rash_post": ["brote"],
    "artralgias_post": ["dolor articular"],
    "insomnio_post": ["insomnio"],
    "ansiedad_post": ["ansiedad"],
    "depresion_post": ["depresion"],
    "trombo_post": ["hinchazon de pierna", "disnea"],
    "miocarditis_post": ["dolor de pecho", "palpitaciones"],
    "diabetes_nueva": ["mucha sed", "orina mucho"],
    "tiroides_post": ["palpitaciones", "temblor"],
    "fatiga_cronica": ["fatiga"],
    "disnea_esfuerzo": ["disnea de esfuerzo"],
    "tos_seca": ["tos seca"],
    "dolor_toracico_atipico": ["dolor toracico"],
    "palpitaciones_esfuerzo": ["palpitaciones"],
    "sincope_esfuerzo": ["desmayo al hacer ejercicio"],
    "edema_post": ["hinchazon"],
    "fiebre_post": ["fiebre"],
    "rash_post2": ["brote"],
    "dolor_articular_post": ["dolor articular"],
    "cefalea_post": ["dolor de cabeza"],
    "mareo_post": ["mareo"],
    "insomnio_post2": ["insomnio"],
    "ansiedad_post2": ["ansiedad"],
    "depresion_post2": ["depresion"],
    "niebla_post": ["niebla"],
    "fatiga_post2": ["cansancio"],
    "disnea_post2": ["falta de aire"],
    "tos_post": ["tos"],
    "dolor_pecho_post": ["dolor de pecho"],
    "palpitaciones_post2": ["palpitaciones"],
    "sincope_post": ["desmayo"],
    "edema_post2": ["hinchazon de piernas"],
    "dolor_pierna_post": ["dolor de pierna"],
    "disnea_subita_post": ["disnea subita"],
    "hemoptisis_post": ["tos con sangre"],
    "dolor_toracico_pleuritico_post": ["dolor al respirar"],
    "taquicardia_post": ["taquicardia"],
    "hipoxia_post": ["saturacion baja"],
    "fiebre_post2": ["fiebre"],
    "tos_productiva_post": ["tos con flema"],
    "disnea_post3": ["disnea"],
    "dolor_toracico_post2": ["dolor toracico"],
    "confusion_post": ["confusion"],
    "debilidad_post": ["debilidad"],
    "caidas": ["se cae"],
    "incontinencia": ["incontinencia"],
    "delirium": ["delirium", "confusion aguda"],
    "demencia": ["olvido", "demencia"],
    "parkinson": ["temblor", "rigidez", "parkinson"],
    "acv_previo": ["acv", "derrame", "trombosis cerebral"],
    "epilepsia": ["epilepsia"],
    "migrana_cronica": ["migrana"],
    "cefalea_cronica": ["dolor de cabeza cronico"],
    "lumbalgia_cronica": ["dolor lumbar cronico"],
    "artrosis": ["artrosis"],
    "artritis_reumatoide": ["artritis reumatoide"],
    "gota": ["gota", "podagra"],
    "lupus": ["lupus"],
    "fibromialgia": ["fibromialgia"],
    "osteoporosis": ["osteoporosis"],
    "fractura_fragilidad": ["fractura por caida"],
    "caida_anciano": ["se cayo"],
    "sincope_anciano": ["desmayo"],
    "mareo_anciano": ["mareo"],
    "debilidad_anciano": ["debilidad"],
    "confusion_anciano": ["confusion"],
    "fiebre_anciano": ["fiebre"],
    "tos_anciano": ["tos"],
    "disnea_anciano": ["disnea"],
    "dolor_toracico_anciano": ["dolor de pecho"],
    "dolor_abdominal_anciano": ["dolor abdominal"],
    "estrenimiento_anciano": ["estrenimiento"],
    "incontinencia_anciano": ["incontinencia"],
    "retencion_anciano": ["no orina"],
    "itu_anciano": ["orina fetida", "confusion"],
    "deshidratacion_anciano": ["deshidratacion"],
    "hipotension_ortostatica": ["mareo al pararse"],
    "polifarmacia": ["muchos medicamentos"],
    "caida_medicamentos": ["benzodiacepina", "antihipertensivo"],
    "ulcera_presion": ["escara", "ulcera por presion"],
    "desnutricion_anciano": ["bajo de peso", "no come"],
    "disfagia_anciano": ["se atora", "tos al comer"],
    "neumonia_aspirativa": ["tos al comer", "fiebre"],
    "dolor_anciano": ["dolor"],
    "depresion_anciano": ["tristeza", "no quiere comer"],
    "insomnio_anciano": ["no duerme"],
    "agitacion_anciano": ["agitado"],
    "deambulacion": ["camina de noche"],
    "cuidador": ["el cuidador refiere"],
    "dependencia": ["no se vale por si mismo"],
    "fragilidad": ["fragil"],
    "sarcopenia": ["perdida de masa muscular"],
    "caquexia": ["muy delgado"],
    "edema_anciano": ["hinchazon"],
    "ulcera_pie": ["ulcera en el pie"],
    "pie_diabetico": ["pie diabetico"],
    "celulitis_anciano": ["pierna roja"],
    "tvp_anciano": ["pierna hinchada"],
    "isquemia_anciano": ["pie frio", "dolor de pierna al caminar"],
    "claudicacion": ["dolor al caminar", "claudicacion"],
    "ulcera_arterial": ["ulcera dolorosa"],
    "ulcera_venosa": ["ulcera en maleolo"],
    "pie_diabetico_infectado": ["pie diabetico", "secrecion", "fiebre"],
    "osteomielitis_pie": ["ulcera profunda", "hueso"],
    "gangrena": ["gangrena", "necrosis", "dedo negro"],
    "amputacion_previa": ["amputado"],
    "dolor_reposo": ["dolor en reposo"],
    "frialdad": ["pie frio"],
    "palidez_miembro": ["pie palido"],
    "ausencia_pulsos": ["no se palpan pulsos"],
    "llenado_lento": ["llenado lento"],
    "rubor_declive": ["se pone rojo al bajar la pierna"],
    "ulcera": ["ulcera"],
    "secrecion_ulcera": ["secrecion"],
    "mal_olor": ["mal olor"],
    "fiebre_ulcera": ["fiebre"],
    "crepitacion": ["crepitacion"],
    "gas": ["gas en tejidos"],
    "dolor_desproporcionado_piel": ["dolor desproporcionado"],
    "progresion_rapida": ["avanzo rapido"],
    "ampollas": ["ampollas", "flictenas"],
    "necrosis_piel": ["necrosis"],
    "anestesia_piel": ["anestesia de la piel"],
    "toxicidad_sistemica": ["fiebre", "hipotension", "confusion"],
    "inmunosupresion_piel": ["diabetes", "inmunosupresion"],
    "mordedura_piel": ["mordedura"],
    "agua": ["exposicion a agua", "agua dulce", "agua salada"],
    "suelo": ["herida contaminada con tierra"],
    "cirugia_piel": ["herida quirurgica"],
    "dispositivo": ["cateter", "sonda"],
    "protesis": ["protesis"],
    "ulcera_presion_infectada": ["escara con secrecion"],
    "absceso_piel": ["absceso"],
    "forunculo": ["forunculo", "nacido"],
    "hidradenitis": ["hidradenitis", "abscesos en axila"],
    "foliculitis": ["foliculitis"],
    "impetigo_adulto": ["impetigo"],
    "erisipela_adulto": ["erisipela"],
    "celulitis_adulto": ["celulitis"],
    "fascitis_adulto": ["fascitis"],
    "mionecrosis": ["gangrena gaseosa"],
    "piomiositis": ["dolor muscular", "fiebre"],
    "bursitis": ["bursitis"],
    "artritis_septica_adulto": ["articulacion caliente", "fiebre"],
    "osteomielitis_adulto": ["dolor oseo", "fiebre"],
    "espondilodiscitis": ["dolor de espalda", "fiebre"],
    "absceso_epidural": ["dolor de espalda", "fiebre", "debilidad"],
    "endocarditis_piel": ["fiebre", "soplo", "lesiones en piel"],
    "meningococcemia": ["fiebre", "petequias", "purpura"],
    "rickettsia": ["fiebre", "cefalea", "exantema", "picadura de garrapata"],
    "leptospira_piel": ["fiebre", "mialgias", "ictericia", "conjuntivitis"],
    "dengue_piel": ["fiebre", "exantema", "dolor retroocular"],
    "chikungunya": ["fiebre", "artralgias intensas"],
    "zika": ["fiebre", "exantema", "conjuntivitis", "embarazo"],
    "sarampion_adulto": ["fiebre", "exantema", "tos", "conjuntivitis"],
    "varicela_adulto": ["vesiculas", "fiebre"],
    "herpes_zoster": ["dolor", "vesiculas en dermatoma"],
    "herpes_simple": ["vesiculas", "dolor"],
    "eritema_multiforme": ["lesiones en diana"],
    "stevens_johnson": ["ampollas", "mucosas", "farmaco nuevo"],
    "net": ["desprendimiento de piel", "farmaco"],
    "dress": ["exantema", "fiebre", "eosinofilia", "farmaco"],
    "urticaria_adulto": ["ronchas", "prurito"],
    "angioedema": ["hinchazon de labios", "lengua"],
    "anafilaxia_adulto": ["ronchas", "disnea", "hipotension", "hinchazon"],
    "farmaco_nuevo": ["empezo un medicamento", "antibiotico nuevo"],
    "aine_alergia": ["aine"],
    "penicilina": ["penicilina", "amoxicilina"],
    "contraste": ["contraste"],
    "latex": ["latex"],
    "alimento": ["despues de comer"],
    "picadura_adulto": ["picadura"],
    "ejercicio": ["despues de ejercicio"],
    "idiopatica": [],
    "frio": ["urticaria por frio"],
    "presion": ["urticaria por presion"],
    "sol": ["urticaria solar"],
    "agua_urticaria": ["urticaria acuagenica"],
    "colinergica": ["urticaria por calor", "ejercicio"],
    "cronica": ["ronchas de mas de 6 semanas"],
    "aguda": ["ronchas de menos de 6 semanas"],
    "prurito_sin_lesion": ["picazon sin lesiones"],
    "ictericia_prurito": ["ictericia", "prurito"],
    "renal_prurito": ["enfermedad renal", "prurito"],
    "tiroides_prurito": ["tiroides"],
    "linfoma_prurito": ["prurito", "perdida de peso", "sudoracion"],
    "escabiosis_adulto": ["prurito nocturno", "contactos"],
    "piojos": ["piojos", "liendres"],
    "chinches": ["chinches"],
    "dermatitis": ["eccema", "dermatitis"],
    "psoriasis": ["psoriasis", "placas", "escamas"],
    "pitiriasis": ["pitiriasis"],
    "tinea": ["tinea", "hongo", "placa anular"],
    "candidiasis": ["candidiasis", "placas"],
    "vitiligo": ["manchas blancas"],
    "melasma": ["manchas en la cara"],
    "acne_adulto": ["acne"],
    "rosacea": ["rosacea"],
    "dermatitis_seborreica": ["caspa", "descamacion"],
    "alopecia": ["caida de cabello"],
    "onicomicosis": ["unas gruesas"],
    "verruga": ["verruga"],
    "molusco": ["molusco"],
    "herpes_labial": ["fuego", "herpes labial"],
    "aftas": ["aftas"],
    "ulcera_oral": ["ulcera en la boca"],
    "leucoplasia": ["placa blanca"],
    "candidiasis_oral_adulto": ["placas blancas"],
    "gingivitis": ["encias"],
    "absceso_dental_adulto": ["dolor de muela"],
    "trauma_dental_adulto": ["golpe en diente"],
    "sangrado_encias_adulto": ["sangrado de encias"],
    "halitosis": ["mal aliento"],
    "xerostomia": ["boca seca"],
    "sialolitiasis": ["dolor al comer", "glandula hinchada"],
    "parotiditis": ["paperas", "parotida hinchada"],
    "masa_cuello": ["masa en el cuello", "ganglio"],
    "bocio": ["bocio", "tiroides grande"],
    "nodulo_tiroideo": ["nodulo tiroideo"],
    "hipertiroidismo": ["palpitaciones", "temblor", "bajo de peso", "calor"],
    "hipotiroidismo": ["cansancio", "frio", "estrenimiento", "aumento de peso"],
    "tiroiditis": ["dolor en cuello", "fiebre", "tiroides"],
    "mixedema": ["edema", "hipotiroidismo"],
    "tormenta_tiroidea": ["fiebre", "taquicardia", "agitacion", "hipertiroidismo"],
    "crisis_adrenal": ["hipotension", "dolor abdominal", "hiperpigmentacion", "suspendio esteroides"],
    "cushing": ["cara de luna", "estrias", "hipertension", "diabetes"],
    "feocromocitoma": ["crisis de hipertension", "cefalea", "palpitaciones", "sudoracion"],
    "hiperaldosteronismo": ["hipertension", "hipokalemia"],
    "hiperparatiroidismo": ["calculos", "dolor oseo", "calcio alto"],
    "hipoparatiroidismo": ["calambres", "tetania", "calcio bajo"],
    "diabetes_tipo1": ["joven", "poliuria", "polidipsia", "bajo de peso"],
    "diabetes_tipo2": ["poliuria", "polidipsia", "obesidad"],
    "cad": ["diabetes", "vomito", "dolor abdominal", "kussmaul", "aliento cetona"],
    "ehh": ["diabetes", "deshidratacion", "alteracion", "glucemia muy alta"],
    "hipoglucemia": ["sudoracion", "temblor", "confusion", "glucometria baja"],
    "pie_diabetico_adulto": ["ulcera", "diabetes"],
    "retinopatia": ["vision borrosa", "diabetes"],
    "nefropatia": ["proteinuria", "diabetes"],
    "neuropatia": ["hormigueo", "diabetes"],
    "dislipidemia": ["colesterol"],
    "obesidad_adulto": ["obesidad"],
    "sindrome_metabolico": ["obesidad", "hta", "diabetes"],
    "gota_adulto": ["dolor de primer dedo", "articulacion roja"],
    "pseudogota": ["rodilla hinchada", "anciano"],
    "artritis_reumatoide_adulto": ["rigidez matutina", "manos", "simetrica"],
    "lupus_adulto": ["fotosensibilidad", "rash malar", "artritis", "aftas"],
    "espondilitis": ["lumbalgia inflamatoria", "joven", "rigidez"],
    "artritis_reactiva": ["artritis", "uretritis", "conjuntivitis"],
    "artritis_psoriasica": ["psoriasis", "artritis"],
    "polimialgia": ["dolor de hombros", "anciano", "rigidez"],
    "arteritis_temporal": ["cefalea", "claudicacion mandibular", "anciano", "dolor de cuero cabelludo"],
    "fibromialgia_adulto": ["dolor generalizado", "fatiga", "sueno no reparador"],
    "osteoartritis": ["dolor articular mecanico", "anciano"],
    "bursitis_adulto": ["dolor periarticular"],
    "tendinitis": ["dolor al mover", "tendon"],
    "hombro_doloroso": ["dolor de hombro"],
    "lumbalgia_mecanica": ["dolor lumbar", "empeora con movimiento"],
    "ciatica": ["dolor irradiado a pierna"],
    "estenosis_canal": ["dolor al caminar", "mejora al flexionar"],
    "fractura_vertebral": ["dolor lumbar", "osteoporosis", "trauma minimo"],
    "espondilodiscitis_adulto": ["dolor lumbar", "fiebre"],
    "cancer_columna": ["dolor lumbar", "cancer", "nocturno", "perdida de peso"],
    "cauda_equina": ["anestesia en silla", "incontinencia", "debilidad de piernas"],
    "sindrome_medular": ["nivel sensitivo", "debilidad"],
    "mielitis": ["debilidad", "nivel", "esfinteres"],
    "guillain_barre": ["debilidad ascendente", "arreflexia", "despues de infeccion"],
    "miastenia": ["fatiga", "ptosis", "diplopia", "empeora al final del dia"],
    "botulismo": ["diplopia", "disfagia", "debilidad descendente"],
    "acv_isquemico": ["deficit focal subito", "hemiparesia", "afasia"],
    "acv_hemorragico": ["deficit focal", "cefalea", "vomito", "hipertension"],
    "ait": ["deficit focal que resolvio"],
    "hsa": ["cefalea en trueno", "peor dolor"],
    "trombosis_venosa_cerebral": ["cefalea", "convulsion", "deficit", "puerperio", "anticonceptivos"],
    "meningitis_adulto": ["fiebre", "cefalea", "rigidez de nuca"],
    "encefalitis_adulto": ["fiebre", "alteracion", "convulsion", "cambio de conducta"],
    "absceso_cerebral": ["cefalea", "fiebre", "deficit", "foco infeccioso"],
    "tumor_cerebral": ["cefalea progresiva", "deficit", "convulsion", "vomito"],
    "hipertension_intracraneana": ["cefalea", "vomito", "papiledema", "vision"],
    "hidrocefalia": ["cefalea", "alteracion de la marcha", "incontinencia"],
    "hematoma_subdural": ["cefalea", "trauma", "anticoagulacion", "anciano", "alteracion"],
    "conmocion_adulto": ["trauma", "cefalea", "amnesia"],
    "epilepsia_adulto": ["crisis", "convulsion"],
    "estatus_adulto": ["crisis de mas de 5 minutos", "crisis repetidas sin recuperar"],
    "sincope_adulto": ["desmayo"],
    "vertigo_periferico": ["vertigo", "nistagmo", "nauseas", "sin deficit"],
    "vertigo_central": ["vertigo", "deficit", "diplopia", "disartria", "ataxia"],
    "vppb": ["vertigo al girar en la cama", "segundos"],
    "neuritis_vestibular": ["vertigo continuo", "dias", "nauseas"],
    "meniere": ["vertigo", "hipoacusia", "acufenos", "plenitud"],
    "laberintitis": ["vertigo", "hipoacusia", "otitis"],
    "migraña_vestibular": ["vertigo", "migrana"],
    "hipotension_ortostatica_adulto": ["mareo al pararse"],
    "anemia_mareo": ["mareo", "palidez"],
    "hipoglucemia_mareo": ["mareo", "sudoracion"],
    "ansiedad_mareo": ["mareo", "ansiedad", "hormigueo"],
    "farmaco_mareo": ["empezo medicamento", "mareo"],
    "acv_fosa_posterior": ["vertigo", "cefalea", "ataxia", "diplopia"],
    "diseccion_vertebral": ["dolor de cuello", "vertigo", "trauma", "manipulacion"],
    "cefalea_cervicogenica": ["dolor de cuello", "cefalea"],
    "neuralgia_trigemino": ["dolor facial en descargas", "gatillo"],
    "paralisis_facial": ["paralisis facial", "no cierra el ojo"],
    " Ramsay": ["vesiculas en oido", "paralisis facial"],
    "ramsay_hunt": ["vesiculas en oido", "paralisis facial"],
    "otalgia_adulto": ["dolor de oido"],
    "otitis_media": ["otalgia", "fiebre", "hipoacusia"],
    "otitis_externa_adulto": ["dolor al mover el pabellon", "otorrea"],
    "mastoiditis_adulto": ["dolor mastoideo", "fiebre"],
    "colesteatoma": ["otorrea cronica", "hipoacusia"],
    "cuerpo_extrano_oido_adulto": ["cuerpo extrano"],
    "trauma_oido": ["golpe", "otororragia"],
    "barotrauma": ["avion", "buceo", "dolor de oido"],
    "tapon_cerumen": ["tapon", "hipoacusia"],
    "hipoacusia_subita": ["dejo de oir de un lado"],
    "acufeno": ["zumbido"],
    "vertigo_oido": ["vertigo"],
    "odinofagia_adulto": ["dolor de garganta"],
    "faringitis_adulto": ["odinofagia", "fiebre"],
    "amigdalitis_adulto": ["placas", "fiebre", "odinofagia"],
    "mononucleosis_adulto": ["odinofagia", "fatiga", "adenopatias"],
    "absceso_periamigdalino_adulto": ["trismus", "voz gangosa", "uvula desviada"],
    "epiglotitis_adulto": ["odinofagia intensa", "babeo", "estridor"],
    "cuerpo_extrano_faringe_adulto": ["espina"],
    "difteria": ["membranas", "odinofagia"],
    "candidiasis_faringe": ["placas", "inmunosupresion", "antibioticos"],
    "its_faringe": ["odinofagia", "conducta sexual"],
    "cancer_laringe": ["disfonia", "odinofagia", "tabaquismo"],
    "disfonia": ["ronquera", "disfonia"],
    "laringitis": ["ronquera", "tos"],
    "tos_adulto": ["tos"],
    "tos_aguda": ["tos de pocos dias"],
    "tos_subaguda": ["tos de 3 a 8 semanas"],
    "tos_cronica_adulto": ["tos de mas de 8 semanas"],
    "resfriado": ["rinorrea", "odinofagia", "tos", "malestar"],
    "influenza_adulto": ["fiebre", "mialgias", "tos", "cefalea"],
    "covid_adulto": ["fiebre", "tos", "anosmia"],
    "bronquitis": ["tos", "sin disnea importante"],
    "neumonia_adulto": ["fiebre", "tos", "disnea", "dolor pleuritico"],
    "tb_adulto": ["tos cronica", "sudoracion", "perdida de peso"],
    "asma_adulto": ["sibilancias", "disnea", "tos nocturna"],
    "epoc_adulto": ["disnea", "tos", "tabaquismo", "biomasa"],
    "tep_adulto": ["disnea subita", "dolor pleuritico", "taquicardia"],
    "ic_adulto": ["disnea", "ortopnea", "edema"],
    "neumotorax_adulto": ["dolor toracico subito", "disnea"],
    "derrame_adulto": ["disnea", "matidez"],
    "cancer_pulmon": ["tos", "hemoptisis", "perdida de peso", "tabaquismo"],
    "cuerpo_extrano_adulto": ["atragantamiento", "tos"],
    "reflujo_tos": ["tos", "pirosis"],
    "ieca_tos": ["tos", "enalapril"],
    "goteo_nasal": ["goteo", "carraspeo"],
    "tos_psicogena": [],
    "hemoptisis_adulto": ["hemoptisis"],
    "epistaxis": ["sangrado nasal", "epistaxis"],
    "rinosinusitis": ["congestion", "dolor facial", "rinorrea"],
    "rinitis_alergica": ["estornudos", "prurito nasal", "rinorrea clara"],
    "poliposis": ["obstruccion nasal", "anosmia"],
    "cuerpo_extrano_nariz_adulto": ["cuerpo extrano"],
    "trauma_nasal": ["golpe en la nariz"],
    "fractura_nasal": ["deformidad nasal"],
    "epistaxis_posterior": ["sangrado abundante", "sangre por la boca"],
    "epistaxis_anticoagulado": ["sangrado", "anticoagul"],
    "epistaxis_hta": ["sangrado", "presion alta"],
    "ojo_rojo_adulto": ["ojo rojo"],
    "conjuntivitis_adulto": ["ojo rojo", "secrecion", "lagrimeo"],
    "conjuntivitis_alergica": ["ojo rojo", "prurito", "bilateral"],
    "queratitis_adulto": ["dolor", "fotofobia", "ojo rojo"],
    "uveitis_adulto": ["dolor", "fotofobia", "vision"],
    "glaucoma_adulto": ["dolor intenso", "halos", "nauseas", "ojo rojo"],
    "escleritis": ["dolor intenso", "ojo rojo", "enfermedad autoinmune"],
    "episcleritis": ["ojo rojo", "molestia leve"],
    "hemorragia_subconjuntival": ["mancha roja", "sin dolor"],
    "cuerpo_extrano_ojo_adulto": ["cuerpo extrano", "sensacion"],
    "trauma_ojo_adulto": ["golpe"],
    "quemadura_ojo_adulto": ["salpicadura", "quimico"],
    "celulitis_preseptal": ["parpado hinchado", "sin dolor al mover"],
    "celulitis_orbitaria_adulto": ["ojo hinchado", "dolor al mover", "fiebre", "proptosis"],
    "dacriocistitis": ["lagrimal hinchado"],
    "orzuelo": ["orzuelo", "chalazion"],
    "blefaritis": ["parpados", "costras"],
    "ojo_seco": ["ojo seco", "arenilla"],
    "pterigion": ["pterigion"],
    "catarata": ["vision borrosa", "anciano"],
    "glaucoma_cronico": ["perdida visual", "antecedente"],
    "dmre": ["vision central", "anciano"],
    "desprendimiento_retina": ["destellos", "moscas", "cortina"],
    "oclusion_arteria_retina": ["perdida visual subita", "indolora"],
    "neuritis_optica": ["perdida visual", "dolor al mover", "joven"],
    "papiledema_adulto": ["cefalea", "vision", "papiledema"],
    "diplopia_adulto": ["vision doble"],
    "ptosis_adulto": ["parpado caido"],
    "anisocoria_adulto": ["pupilas desiguales"],
    "dolor_ocular": ["dolor de ojo"],
    "perdida_visual": ["perdida visual"],
    "trauma_ocular_adulto": ["trauma ocular"],
}

try:
    from localmed.clinical_nlp_mi import FINDING_LEXICON_MI

    for _key, _phrases in FINDING_LEXICON_MI.items():
        _bucket = FINDING_LEXICON.setdefault(_key, [])
        for _phrase in _phrases:
            if _phrase not in _bucket:
                _bucket.append(_phrase)
except ImportError:
    pass

# Hallazgos propios de Ginecología y Obstetricia. Se agregan sin borrar los generales.
try:
    from localmed.ginecologia_findings import GINECOLOGIA_FINDINGS
except ImportError:  # pragma: no cover
    GINECOLOGIA_FINDINGS = {}
for _finding, _phrases in GINECOLOGIA_FINDINGS.items():
    _current = FINDING_LEXICON.setdefault(_finding, [])
    for _phrase in _phrases:
        if _phrase not in _current:
            _current.append(_phrase)



def normalize(text: str) -> str:
    text = (text or "").lower().replace("_", " ")
    text = "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")
    text = text.replace("caberza", "cabeza")
    return re.sub(r"\s+", " ", text).strip()


# Palabras vacías que el paciente o el médico ponen o quitan sin cambiar el sentido:
# "dolor en el pecho", "dolor de pecho" y "dolor del pecho" deben coincidir.
_FILLER = {
    "el", "la", "los", "las", "un", "una", "unos", "unas", "en", "de", "del", "al",
    "mi", "mis", "su", "sus", "me", "le", "se", "muy",
}
# Coloquialismos llevados a una sola palabra, tanto en el texto como en el léxico.
_THESAURUS = {
    alias: word
    for word, aliases in {
        "barriga": "panza guata tripa buche",
        "bola": "pelota pelotica pelotita bolita bulto pepa chichon bolas bolitas",
        "seno": "teta tetas senos chichi",
        "fiebre": "calentura calenturas",
        "diarrea": "soltura churria churrias churrio",
        "heces": "popo caca materia popis",
        "serpiente": "culebra vibora serpientes culebras",
        "escorpion": "alacran alacranes escorpiones",
        "rigido": "tieso tiesa rigida",
        "gripa": "gripe",
        "costilla": "costillas",
        "horrible": "terrible insoportable espantoso berraco",
        "aro": "aros halo halos",
        "respiracion": "respiro",
        "infante": "bebe bebecito",
    }.items()
    for alias in aliases.split()
}
_TOKEN = re.compile(r"\w+(?:[.,/]\d+)*|[^\w\s]")


def canon(text: str) -> str:
    """Texto normalizado, sin palabras vacías y con la puntuación como token aparte."""
    text = normalize(re.sub(r"[\r\n]+", " . ", text or ""))
    return " ".join(_THESAURUS.get(token, token) for token in _TOKEN.findall(text) if token not in _FILLER)


@lru_cache(maxsize=16384)
def _canon_phrase(phrase: str) -> str:
    return canon(phrase)


def case_blob(case: dict[str, Any]) -> str:
    parts: list[str] = []

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif value not in (None, "") and not isinstance(value, bool):
            parts.append(re.sub(r"[\r\n]+", " . ", str(value)))

    walk(case)
    # El punto separa campos: una negación al final de uno no debe alcanzar al siguiente.
    return normalize(" . ".join(parts))


_VERB = r"(?:presenta|presento|refiere|reporta|manifiesta|tiene|tuvo|hay|hubo|siente|describe|evidencia|observa|palpa|ausculta)"
_CUE = re.compile(
    r"(?<!\w)(?:"
    r"(?P<list>niega|niegan|niego|negando|no (?:ha |han )?(?:" + _VERB + r"|presentado|tenido)|ausencia|negativo para|descarta)"
    r"|(?P<first>no (?:tengo|siento|he (?:tenido|sentido|presentado)))"
    r"|(?P<short>sin|tampoco)"
    r"|(?P<adjacent>no|ni)"
    r")(?!\w)"
)
# Cierran el alcance de la negación.
_BREAK = re.compile(
    r"[.;:!?()]|(?<!\w)(?:pero|aunque|sin embargo|salvo|excepto|con|presenta|presento|refiere|tiene|consulta|acude|"
    r"ingresa|ahora|actualmente|hoy|desde|ademas|si)(?!\w)"
)
# Rasgos que solo se describen de un síntoma que sí existe.
_AFFIRMS = re.compile(
    r"(?<!\w)(?:desde|hace|inicio|intens[oa]|sever[oa]|opresiv[oa]|irradiad[oa]|irradia|subit[oa]|progresiv[oa]|"
    r"persistente|abundante|x \d+|\d+ (?:h|hora|horas|dia|dias|semana|semanas|mes|meses))(?!\w)"
)
_POST_NEGATION = re.compile(r"^ (?:(?::|=) (?:no|negativ[oa]|ausente|negad[oa])(?= [^\w]|$)|(?:negativ[oa]|ausente|negad[oa])s?(?!\w))")
_FAMILY = re.compile(r"(?<!\w)antecedentes? (?:heredo ?)?familiar(?:es)?(?!\w)[^.;]*$")


def is_negated(text: str, start: int, end: int | None = None) -> bool:
    """Decide si la mención en text[start:end] está negada. `text` debe venir de canon().

    Ante la duda se considera presente: una bandera roja de más es menos grave
    que una omitida.
    """
    if end is not None and _POST_NEGATION.match(text[end:]):
        return True
    cue = None
    for cue in _CUE.finditer(text, max(0, start - 160), start):
        pass
    if cue is None:
        return False
    between = text[cue.end() : start]
    if _BREAK.search(between):
        return False
    if cue.group("adjacent"):
        return not between.strip()
    # "No tengo apetito y dolor abdominal": en primera persona la "y" abre una queja nueva.
    if cue.group("first") and re.search(r"(?<!\w)y(?!\w)", between):
        return False
    if "," not in between:
        return True
    segment = re.split(r"[,.;]", text[start:], maxsplit=1)[0]
    if _AFFIRMS.search(segment):
        return False
    if cue.group("list"):
        return True
    # "sin fiebre, tos ni disnea" niega toda la lista; "sin fiebre, dolor toracico" no.
    clause = re.split(r"[.;]", text[cue.end() :], maxsplit=1)[0]
    clause = _BREAK.split(clause, maxsplit=1)[0]
    joiner = max(clause.rfind(" ni "), clause.rfind(" o "))
    return joiner >= 0 and cue.end() + joiner + 40 >= start


@lru_cache(maxsize=4096)
def _pattern_parts(phrase: str) -> tuple[re.Pattern[str], ...]:
    parts = []
    for part in phrase.split("+"):
        part = part.strip()
        options = []
        for option in part.split("/"):
            stem = normalize(option.rstrip("*="))
            stem = _THESAURUS.get(stem, stem)
            ending = r"\w*" if option.endswith("*") else "" if option.endswith("=") else r"(?:s|es)?"
            options.append(re.escape(stem) + ending)
        parts.append(re.compile(r"(?<!\w)(?:" + "|".join(options) + r")(?!\w)"))
    return tuple(parts)


@lru_cache(maxsize=256)
def _segments(text: str) -> tuple[tuple[int, str], ...]:
    """Tramos entre signos de puntuación con su posición de inicio."""
    out, start = [], 0
    for match in re.finditer(r"[.,;:()?!]", text):
        out.append((start, text[start : match.start()]))
        start = match.end()
    out.append((start, text[start:]))
    return tuple(out)


def is_pattern(phrase: str) -> bool:
    return "+" in phrase or phrase.endswith("*")


def _find_pattern(text: str, phrase: str) -> list[tuple[int, int]]:
    """Patrón de conceptos: "hinchad*+pierna" = ambas ideas en el mismo tramo, en cualquier orden.

    "/" separa alternativas, "*" acepta cualquier terminación y "=" exige el singular.
    """
    spans = []
    parts = _pattern_parts(phrase)
    for offset, segment in _segments(text):
        found = [part.search(segment) for part in parts]
        if all(found):
            spans.append((offset + min(m.start() for m in found), offset + max(m.end() for m in found)))
    return spans


def find_mentions(text: str, phrase: str) -> list[tuple[int, int]]:
    """Posiciones de una frase como palabra completa (tolera plural). `text` viene de canon()."""
    if is_pattern(phrase):
        return _find_pattern(text, phrase)
    needle = _canon_phrase(phrase)
    spans: list[tuple[int, int]] = []
    if not needle:
        return spans
    start = 0
    while (idx := text.find(needle, start)) >= 0:
        end = idx + len(needle)
        start = idx + 1
        if idx and (text[idx - 1].isalnum()):
            continue
        for suffix in ("es", "s", ""):
            if text.startswith(suffix, end) and not text[end + len(suffix) : end + len(suffix) + 1].isalnum():
                spans.append((idx, end + len(suffix)))
                break
    return spans


def affirmed(text: str, phrase: str) -> bool:
    """True si la frase aparece al menos una vez sin negar. `text` viene de canon()."""
    return any(not is_negated(text, a, b) for a, b in find_mentions(text, phrase))


# Frases demasiado inespecíficas para el hallazgo al que estaban asignadas.
# Ejemplo: "confusión" no demuestra hipoglucemia y "Glasgow 15" no es alteración de conciencia.
_MISLEADING: dict[str, set[str]] = {
    "alteracion_conciencia": {"glasgow"},
    "angioedema": {"lengua"},
    "exposicion_co": {"gas"},
    "glasgow_bajo": {"glasgow"},
    "hipoglucemia": {"confusion", "sudoracion", "temblor"},
    "encefalopatia_hep": {"confusion", "cirrosis"},
    "infeccion_urinaria_anciano": {"confusion"},
    "tirotoxicosis": {"tiroides", "bocio", "perdida peso", "temblor"},
    "nefropatia": {"diabetes"},
    "neuropatia": {"diabetes"},
    "neumonia_pjp": {"vih", "neumonia", "tos seca"},
    "neutropenia_fiebre": {"quimioterapia"},
    "kawasaki": {"conjuntivitis", "exantema"},
    "shock": {"llenado capilar"},
    "deshidratacion": {"pliegue"},
    "pliegue_lento": {"pliegue"},
    "inicio_subito": {"golpe"},
    "romaña": {"parpado hinchado"},
    "muy_delgado": {"delgado"},
    "dolor_anexial": {"anexo"},
    "dolor_unilateral": {"anexo"},
}
# Hallazgos citados por el catálogo que no tenían ninguna frase asociada.
_MISSING_PHRASES: dict[str, list[str]] = {
    "acetaminofen": ["acetaminofen", "paracetamol"],
    "arreflexia": ["arreflexia", "sin reflejos", "reflejos abolidos", "reflejos ausentes"],
    "asimetria_facial": ["asimetria facial", "desviacion de la boca", "boca torcida", "cara torcida", "desviacion de la comisura"],
    "ataxia": ["ataxia", "marcha inestable", "camina como borracho", "dismetria"],
    "ayuno": ["ayuno", "ayunas", "no ha comido"],
    "deformidad": ["deformidad", "deformado"],
    "disartria": ["disartria", "habla enredada", "lengua enredada", "habla arrastrada", "no puede hablar bien"],
    "dolor_dental": ["dolor dental", "dolor de muela", "dolor de dientes"],
    "dolor_nocturno": ["dolor nocturno", "dolor que despierta en la noche"],
    "dolor_al_mover": ["dolor al mover", "dolor con el movimiento"],
    "escalofrios": ["escalofrios", "escalofrio"],
    "espuma": ["espuma por la boca", "sialorrea espumosa"],
    "estatus_epileptico": ["estatus epileptico", "convulsion prolongada", "convulsiona sin parar"],
    "fibrilacion": ["fibrilacion auricular"],
    "lentes": ["lentes de contacto"],
    "mucosas": ["mucosas secas"],
    "otorrea": ["otorrea", "supuracion de oido", "secrecion por el oido", "le sale pus del oido"],
    "ronchas": ["ronchas", "habones"],
    "sangrado": ["sangrado", "hemorragia", "sangra"],
    "temblor": ["temblor", "tembloroso"],
    "trismus": ["trismus", "no puede abrir la boca"],
    "uretritis": ["uretritis", "secrecion uretral", "pus por el pene"],
    "urticaria": ["urticaria", "habones"],
    "vesiculas": ["vesiculas"],
    "voz_gangosa": ["voz gangosa", "voz de papa caliente", "voz apagada"],
    "somnolencia_hipercapnica": ["somnolencia", "somnoliento"],
}


@lru_cache(maxsize=1)
def _finding_lexicon() -> dict[str, list[str]]:
    """Léxico base más ampliaciones por especialidad en knowledge-base/clinical/findings_*.json."""
    lexicon = {key: list(phrases) for key, phrases in FINDING_LEXICON.items()}

    def extend(extra: dict[str, Any]) -> None:
        for finding, phrases in extra.items():
            if str(finding).startswith("_") or not isinstance(phrases, list):
                continue
            bucket = lexicon.setdefault(str(finding), [])
            bucket.extend(str(phrase) for phrase in phrases if phrase and phrase not in bucket)

    from localmed.paths import repo_root

    for path in sorted((repo_root() / "knowledge-base" / "clinical").glob("findings_*.json")):
        try:
            extra = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(extra, dict):
            extend(extra)
    try:
        from localmed.clinical_nlp_pediatria import PEDIATRIC_FINDING_LEXICON
    except ImportError:
        PEDIATRIC_FINDING_LEXICON = {}
    extend(_MISSING_PHRASES)
    extend(PEDIATRIC_FINDING_LEXICON)
    return lexicon


@lru_cache(maxsize=1)
def _used_findings() -> frozenset[str]:
    """Hallazgos que algún motivo del catálogo usa para puntuar, alertar o sugerir escalas."""
    from localmed.clinical_reasoner import catalog_findings

    return catalog_findings()


_SYMPTOMS = {
    "fiebre", "disnea", "dolor_toracico", "vomito", "convulsion", "alteracion_conciencia", "cefalea", "dolor_abdominal", "diarrea",
    "sangrado_vaginal", "sincope", "deficit_focal", "petequias", "tiraje", "estridor",
}
_NOT_A_SYMPTOM = ("fiebre amarilla", "fiebre reumatica", "ataque ")


@lru_cache(maxsize=1)
def _phrase_index() -> list[tuple[str, tuple[str, ...]]]:
    """Frase canónica -> hallazgos del catálogo que la usan, de la más larga a la más corta.

    Una frase sin hallazgo en uso conserva su lugar con una tupla vacía: "hipertensión
    portal" no debe leerse como "hipertensión".
    """
    used = _used_findings()
    index: dict[str, list[str]] = {}
    for finding, phrases in _finding_lexicon().items():
        for phrase in phrases:
            key = phrase if is_pattern(phrase) else _canon_phrase(phrase)
            if not key:
                continue
            bucket = index.setdefault(key, [])
            if finding in used and finding not in bucket and key not in _MISLEADING.get(finding, ()):
                bucket.append(finding)
    # "Fiebre alta" o "disnea progresiva" siguen siendo fiebre y disnea aunque la frase larga sea de otro hallazgo.
    basic = [(key, finding) for key, findings in index.items() if not is_pattern(key) for finding in findings if finding in _SYMPTOMS]
    for key, bucket in index.items():
        if is_pattern(key) or key.startswith(_NOT_A_SYMPTOM):
            continue
        bucket.extend({finding for base, finding in basic if key.startswith(base + " ") and finding not in bucket})
    return [(key, tuple(index[key])) for key in sorted(index, key=len, reverse=True)]


def extract_findings(text: str) -> dict[str, str]:
    """Devuelve hallazgo -> 'presente' | 'negado'."""
    found: dict[str, str] = {}
    haystack = canon(text)
    occupied = bytearray(len(haystack) + 1)
    for phrase, findings in _phrase_index():
        loose = is_pattern(phrase)
        for idx, end in find_mentions(haystack, phrase):
            # Un patrón abarca palabras sueltas: no bloquea ni es bloqueado por frases exactas.
            if not loose:
                if any(occupied[idx:end]):
                    continue
                occupied[idx:end] = b"\x01" * (end - idx)
            if _FAMILY.search(haystack[:idx]):
                continue
            status = "negado" if is_negated(haystack, idx, end) else "presente"
            for finding in findings:
                if found.get(finding) != "presente":
                    found[finding] = status
    return found


def present(findings: dict[str, str], *keys: str) -> bool:
    return any(findings.get(key) == "presente" for key in keys)


def denied(findings: dict[str, str], *keys: str) -> bool:
    return any(findings.get(key) == "negado" for key in keys)


def age_years(case: dict[str, Any]) -> float | None:
    for key in ("age", "age_years"):
        value = case.get(key)
        if value not in (None, ""):
            try:
                return float(value)
            except (TypeError, ValueError):
                pass
    demo = case.get("demografia") or {}
    if demo.get("edad") not in (None, ""):
        try:
            return float(demo["edad"])
        except (TypeError, ValueError):
            pass
    days = case.get("age_days")
    months = case.get("age_months")
    try:
        if days not in (None, ""):
            return float(days) / 365.0
        if months not in (None, ""):
            return float(months) / 12.0
    except (TypeError, ValueError):
        return None
    return None


def age_days(case: dict[str, Any]) -> float | None:
    value = case.get("age_days")
    try:
        if value not in (None, ""):
            return float(value)
    except (TypeError, ValueError):
        pass
    try:
        if case.get("age_months") not in (None, ""):
            return float(case["age_months"]) * 30.4
    except (TypeError, ValueError):
        pass
    years = age_years(case)
    # "0 años" no dice si es un neonato de 3 días o un lactante de 11 meses.
    if years:
        return years * 365.0
    return None


def vital(case: dict[str, Any], *keys: str) -> float | None:
    vitals = case.get("vitals") or case.get("signos_vitales") or {}
    aliases = {
        "bp_sys": ["bp_sys", "pas_mmhg", "tas_mmhg"],
        "bp_dia": ["bp_dia", "pad_mmhg", "tad_mmhg"],
        "hr": ["hr", "frecuencia_cardiaca", "fc_lpm"],
        "rr": ["rr", "frecuencia_respiratoria", "fr_rpm"],
        "spo2": ["spo2", "spo2_pct"],
        "temp": ["temp", "temperatura_c"],
        "glucose": ["glucose", "glucometria_mg_dl"],
        "gcs": ["gcs", "glasgow"],
    }
    for key in keys:
        for candidate in aliases.get(key, [key]):
            for source in (vitals, case):
                value = source.get(candidate) if isinstance(source, dict) else None
                if value not in (None, ""):
                    try:
                        return float(value)
                    except (TypeError, ValueError):
                        continue
    return None
