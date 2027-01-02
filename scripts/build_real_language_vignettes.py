"""Viñetas ficticias escritas como habla un paciente o anota un médico con prisa.

Miden generalización: evitan a propósito el vocabulario exacto del léxico.
Formato: id | módulo | edad | sexo | motivo | historia | diagnósticos esperados (;) | bandera (sí/no/-) | signos (k=v)
Los esperados deben estar entre los diferenciales mostrados. Bandera 'no' exige que no haya ninguna.
"""
import json
from pathlib import Path

ROWS = """
RL-01|medicina-interna|62|M|siento un peso horrible en el pecho|empezó hace una hora mientras subía escaleras, está sudando frío|coronario|sí|
RL-02|medicina-interna|58|F|dolor de pecho que se corre al brazo izquierdo|niega fiebre. Náuseas y sudoración|coronario|sí|
RL-03|medicina-interna|70|M|amaneció con la boca torcida y no mueve bien el brazo derecho|hablaba raro desde las 6 am|cerebrovascular;isquémico|sí|
RL-04|medicina-interna|34|F|no puedo cerrar el ojo derecho y tengo la cara torcida|sin debilidad en brazos ni piernas, tampoco puede arrugar la frente|Bell|-|
RL-05|medicina-interna|45|M|mordida de una culebra en el pie|hinchazón que ya va por la rodilla, le sangran las encías|bothrópico|sí|
RL-06|pediatria|3|M|se comió una pila de un control|babea y no quiere comer|Pila de botón|sí|
RL-07|pediatria|2|F|estaba comiendo maní, se atoró y quedó tosiendo|silbido en el pecho de un solo lado|Aspiración|sí|
RL-08|medicina-interna|25|F|no quiero seguir viviendo|compró veneno para ratas ayer|suicida|sí|
RL-09|cirugia-general|15|M|dolor muy fuerte en un testículo desde hace 2 horas|vomitó dos veces, lo despertó el dolor|Torsión|sí|
RL-10|medicina-interna|40|M|hormigueo en los pies que va subiendo, ya no puedo caminar|tuvo diarrea hace dos semanas|Guillain|sí|
RL-11|medicina-interna|52|F|tengo la pierna izquierda hinchada y me duele|viaje largo en bus hace 3 días|Trombosis venosa|-|
RL-12|medicina-interna|68|M|la pierna se me puso fría y blanca de un momento a otro|tiene fibrilación auricular|Isquemia aguda|sí|
RL-13|medicina-interna|60|M|agriera y ardor en la boca del estómago|suda frío y le falta el aire, diabético|coronario|sí|
RL-14|medicina-interna|28|M|agriera después de comer|niega sangrado, niega pérdida de peso, no vomita|reflujo;Dispepsia|no|
RL-15|medicina-interna|30|F|mucha tristeza y no duermo|niega ideas suicidas|depresivo|no|
RL-16|cirugia-general|24|F|me duele la barriga abajo a la derecha|empezó en el ombligo y se pasó, vomitó una vez|Apendicitis|-|
RL-17|cirugia-general|71|M|no hago del cuerpo hace 5 días ni boto gases|barriga inflada y vómito|Obstrucción|sí|
RL-18|ginecologia_obstetricia|27|F|se me rompió la fuente|semana 39, líquido claro, sin fiebre|membranas|-|pregnancy_status=embarazada
RL-19|ginecologia_obstetricia|31|F|no siento moverse al bebé desde anoche|36 semanas|fetal|-|pregnancy_status=embarazada
RL-20|ginecologia_obstetricia|24|F|estoy embarazada y estoy manchando|7 semanas, dolor en un lado|ectópico|sí|pregnancy_status=embarazada
RL-21|ginecologia_obstetricia|33|F|dolor de cabeza y veo lucecitas|34 semanas de embarazo|preeclampsia|sí|pregnancy_status=embarazada;bp_sys=168;bp_dia=112
RL-22|pediatria|0|F|calentura desde anoche|come bien|bacteriana|sí|age_days=20;temp=38.6
RL-23|pediatria|0|M|no para de llorar|está sano, gana peso, sin fiebre ni vómito|Cólico|no|age_months=2
RL-24|pediatria|0|M|llora por ratos y encoge las piernitas|popó con sangre, muy decaído|Invaginación|sí|age_months=9
RL-25|pediatria|1|M|tos como de perro en la noche|ronquera y ruido al tomar aire|crup|-|
RL-26|pediatria|5|F|soltura y vómito desde ayer|ojos hundidos, no ha orinado|deshidratación;gastroenteritis|-|
RL-27|medicina-interna|35|M|dolor de cabeza terrible que llegó de golpe|el peor de mi vida, vomitó|subaracnoidea|sí|
RL-28|medicina-interna|22|F|fiebre, dolor de cabeza y el cuello tieso|le molesta la luz|Meningitis|sí|temp=39.2
RL-29|medicina-interna|29|F|dolor de cabeza de siempre, palpita de un lado|le molesta la luz, sin fiebre, no tiene el cuello rígido|Migraña|no|
RL-30|medicina-interna|48|M|vomité sangre|toma ibuprofeno todos los días|péptica|sí|
RL-31|medicina-interna|55|M|popó negro como brea|mareo al pararse|péptica|sí|bp_sys=88;hr=118
RL-32|medicina-interna|66|M|se me fue la vista de un ojo como si bajara una cortina|sin dolor|retina|sí|
RL-33|medicina-interna|74|F|perdí la vista del ojo izquierdo|le duele la sien y al masticar|células gigantes|sí|
RL-34|medicina-interna|50|M|me pica todo y se me pelan los labios y la piel|empezó alopurinol hace 3 semanas, fiebre|Stevens|sí|
RL-35|medicina-interna|33|M|bola en el cuello que crece hace 3 meses|sudo por las noches y he bajado de peso|Linfoma|sí|
RL-36|medicina-interna|45|M|rodilla roja, caliente e hinchada|fiebre desde ayer|séptica|sí|temp=38.8
RL-37|medicina-interna|51|M|el dedo gordo del pie amaneció rojo e hinchado|tomó cerveza el fin de semana, sin fiebre|Gota|-|
RL-38|medicina-interna|60|M|llevo desde ayer sin poder orinar|antes el chorro era débil|próstata;prostática|-|
RL-39|medicina-interna|58|F|no puedo orinar y se me duermen las piernas|dolor de espalda fuerte|medular|sí|
RL-40|medicina-interna|38|M|tiembla y ve bichos en la pared|dejó de tomar trago hace 3 días|Delirium tremens;abstinencia|sí|
RL-41|medicina-interna|81|F|desde ayer está confundida, dice cosas raras|fiebre y orina fétida|Delirium;sepsis;infección|sí|
RL-42|medicina-interna|23|F|abusaron sexualmente de mí anoche||VIH|sí|
RL-43|medicina-interna|36|M|me picó un alacrán|dolor local, nada más|Reacción local|-|
RL-44|pediatria|4|M|lo picó un alacrán|babea mucho y está sudando y vomitando|Escorpionismo|sí|
RL-45|medicina-interna|29|F|me picó una avispa y tengo ronchas por todo el cuerpo|siento la garganta cerrada, me falta el aire|Anafilaxia|sí|
RL-46|medicina-interna|40|F|me mordió un perro de la calle en la mano|no se sabe de quién es el perro|rabia|sí|
RL-47|medicina-interna|57|M|no me pasa la comida, se queda pegada en el pecho|ha bajado 8 kilos|esófago|sí|
RL-48|medicina-interna|42|F|cansancio todo el día y se me cae el pelo|siento mucho frío, estreñida|tiroidea|-|
RL-49|medicina-interna|26|M|gripa hace 2 días|mocos y dolor de garganta, sin dificultad para respirar|viral|no|spo2=97
RL-50|medicina-interna|69|M|gripa que no mejora|respira rápido, fiebre|Neumonía|sí|spo2=86;rr=32
RL-51|cirugia-general|44|F|cólico debajo de las costillas a la derecha después de comer grasa|ojos amarillos y fiebre|colangitis;coledoco;biliar|sí|temp=39
RL-52|cirugia-general|30|M|chuzón en el abdomen con un cuchillo|pálido|penetrante|sí|bp_sys=80;hr=130
RL-53|cirugia-general|30|M|me quemé la cara en un incendio|voz ronca y hollín en la nariz|vía aérea|sí|
RL-54|medicina-interna|19|F|sed todo el tiempo y orino mucho|respira profundo y vomita|Cetoacidosis|sí|glucose=460
RL-55|medicina-interna|64|M|ahogo al acostarme y pies hinchados|duerme con tres almohadas|cardíaca|-|
RL-56|medicina-interna|31|F|ahogo de repente y dolor al respirar hondo|toma anticonceptivos, operada hace 10 días|Tromboembolismo|-|spo2=90;hr=120
RL-57|medicina-interna|27|M|calentura con escalofríos cada dos días|trabaja en una mina en Chocó|Malaria|-|temp=39.5
RL-58|medicina-interna|34|F|fiebre y dolor en los huesos|manchitas en la piel, dolor abdominal fuerte, vive en Girardot|dengue|sí|temp=39
RL-59|medicina-interna|47|M|se tragó un frasco de acetaminofén|hace 3 horas, está tranquilo|medicamentosa;Intoxicación|sí|
RL-60|medicina-interna|39|M|tos hace un mes con flema y sangre|suda de noche, ha adelgazado|Tuberculosis|sí|
"""

# Segundo grupo, escrito después de ajustar el motor con el primero.
ROWS_2 = """
RM-01|medicina-interna|59|M|me aprieta el pecho cuando subo a pie|se quita al descansar, fuma|coronario|-|
RM-02|medicina-interna|72|F|se le enreda la lengua y arrastra la pierna|empezó a las 10|isquémico;cerebrovascular|sí|
RM-03|medicina-interna|31|M|me clavó el aguijón un escorpión|me duele mucho la mano|Escorpionismo;Reacción local|-|
RM-04|pediatria|4|F|se metió una perla en la nariz|está jugando normal|cuerpo extraño|-|
RM-05|medicina-interna|20|M|estoy pensando en acabar con todo|ya escribí una carta para mi mamá|suicida|sí|
RM-06|cirugia-general|13|M|le duele una bola y la tiene hinchada|se despertó llorando y vomitó|Torsión|sí|
RM-07|medicina-interna|55|M|perdí fuerza en las dos piernas desde ayer|le hicieron tratamiento de cáncer de próstata, dolor de espalda|medular|sí|
RM-08|medicina-interna|44|F|pantorrilla dura y caliente|le quitaron el yeso hace una semana|Trombosis venosa|-|
RM-09|medicina-interna|67|F|me arde la boca del estómago y me siento débil|diabética, sudorosa y con náuseas|coronario|sí|
RM-10|medicina-interna|50|M|tres días sin poder dar del cuerpo|vomita y tiene la panza como un tambor|Obstrucción|sí|
RM-11|ginecologia_obstetricia|22|F|tengo un atraso y me duele de un lado|manchado café, prueba positiva|ectópico|sí|pregnancy_test_result=positiva
RM-12|ginecologia_obstetricia|30|F|sangro muchísimo después del parto|tuvo el bebé hace 2 horas|Atonía;posparto|sí|pregnancy_status=posparto;bp_sys=85
RM-13|ginecologia_obstetricia|63|F|volví a manchar después de años sin regla||endometrio|-|
RM-14|ginecologia_obstetricia|37|F|me encontré una pelotica en la teta|no duele|mama|-|
RM-15|pediatria|0|M|está muy caliente y no despierta para comer|15 días de nacido|Sepsis|sí|age_days=15;temp=38.9
RM-16|pediatria|0|F|respira con el pecho hundido y tiene mocos|6 meses, silbidos|bronquiolitis|-|age_months=6
RM-17|pediatria|2|M|le dio un ataque con fiebre y se puso tieso|duró 2 minutos, ya está bien|febril|-|temp=39.4
RM-18|pediatria|7|M|toma mucha agua, se orina en la cama y está flaco|vomita desde ayer|Cetoacidosis;diabetes|-|glucose=420
RM-19|pediatria|3|F|tiene la cara y los pies hinchados al levantarse|orina espumosa|nefrótico|-|
RM-20|pediatria|6|M|está pálido y lleno de morados|cansado, le duelen los huesos|leucemia|sí|
RM-21|medicina-interna|41|F|la cabeza me va a estallar|nunca me había dolido así, comenzó de un segundo a otro|subaracnoidea|sí|
RM-22|medicina-interna|35|F|migraña otra vez, con náuseas|no fiebre, no debilidad|Migraña|no|
RM-23|medicina-interna|62|M|materia fecal negra y pegajosa|toma naproxeno|péptica|sí|
RM-24|medicina-interna|70|M|quedé ciego de un ojo de un momento a otro|sin dolor, hipertenso|arteria central|sí|
RM-25|medicina-interna|58|F|ojo rojo que duele mucho y veo aros en las luces|vómito|glaucoma|sí|
RM-26|medicina-interna|24|F|me salieron ampollas en la boca y los ojos con fiebre|toma carbamazepina hace 15 días|Stevens|sí|
RM-27|medicina-interna|66|M|ampollas en fila en el costado derecho|le ardía antes de salir|zóster|-|
RM-28|medicina-interna|39|M|no aguanto la rodilla, está inflamada y con calentura|se inyecta drogas|séptica|sí|temp=39.1
RM-29|medicina-interna|77|M|no reconoce a los hijos desde anoche|se cayó hace una semana, toma warfarina|subdural;Delirium;hemorrágico|sí|
RM-30|medicina-interna|29|M|ardor para orinar y me sale pus|relaciones sin condón|gonorrea|-|
RM-31|medicina-interna|33|F|el corazón se me quiere salir y tiemblo|he adelgazado, mucho calor|hipertiroidismo|-|
RM-32|medicina-interna|18|F|se me cerró la garganta después de comer camarones|ronchas y mareo|Anafilaxia|sí|bp_sys=78
RM-33|medicina-interna|46|M|ojos amarillos y orina color coca cola|estuvo en una inundación, fiebre y dolor de pantorrillas|leptospirosis|-|temp=39
RM-34|medicina-interna|28|F|me duele al orinar y tengo dolor en el riñón|escalofríos|pielonefritis|-|temp=38.9
RM-35|medicina-interna|61|M|hinchado de los pies y no puede dormir acostado|antecedente de infarto|cardíaca|-|
RM-36|medicina-interna|26|F|me falta la respiración y me hormiguean las manos|exámenes finales, niega dolor en el pecho|ansiedad;pánico|-|spo2=99
RM-37|cirugia-general|52|F|dolor debajo de la costilla derecha tras comer frito|sin fiebre|biliar|-|
RM-38|cirugia-general|60|M|se me salió la hernia y no me entra|vomitó y está muy dolorida|incarcerada;estrangulada|sí|
RM-39|cirugia-general|19|M|puñalada en el tórax|no puede respirar bien|neumotórax|sí|spo2=84
RM-40|cirugia-general|48|M|dolor horrible en el ano con bolita morada|sin fiebre|hemorroid|-|
"""


# Tercer grupo: se midió una sola vez antes de cualquier ajuste (ver docs/EVALUACION_CLINICA.md).
ROWS_3 = """
RN-01|medicina-interna|63|M|siento como un elefante sentado encima del pecho|se me pasó al cuello, estoy empapado|coronario|sí|
RN-02|medicina-interna|49|F|dolor en la quijada y ganas de vomitar|hipertensa y diabética, sudando|coronario|sí|
RN-03|medicina-interna|76|M|se cayó la taza de la mano y no le salen las palabras|pasó hace 40 minutos|isquémico;cerebrovascular|sí|
RN-04|medicina-interna|37|F|veo doble en la tarde y se me caen los párpados|se cansa al masticar|Miastenia|-|
RN-05|medicina-interna|26|M|una mapaná me mordió la pantorrilla|está muy hinchada|bothrópico|sí|
RN-06|medicina-interna|54|M|fumigué el cultivo y estoy salivando mucho|vómito, pupilas chiquitas, sudor|organofosfor|sí|
RN-07|medicina-interna|30|F|ya no le encuentro sentido a la vida|preferiría estar muerta|suicida|sí|
RN-08|medicina-interna|45|M|me quiere explotar la rodilla|fiebre de 39, está colorada|séptica|sí|temp=39
RN-09|medicina-interna|65|F|me ahogo caminando a la cocina|tobillos inflamados, uso dos cojines|cardíaca|-|
RN-10|medicina-interna|23|M|dolor de repente en un lado del pecho y me cuesta respirar|alto y flaco, fuma|Neumotórax|-|spo2=91
RN-11|medicina-interna|52|M|boté sangre por la boca al trasbocar|toma mucho aguardiente, barriga grande|varic;péptica|sí|
RN-12|medicina-interna|40|F|me salió un brote que pica después de la amoxicilina|labios hinchados, se me cierra el pecho|Anafilaxia|sí|
RN-13|medicina-interna|35|M|escalofríos y fiebre que va y viene|llegó de Tumaco hace una semana|Malaria|-|temp=39.4
RN-14|medicina-interna|60|M|orino a gotas y me duele abajo|no he orinado bien en todo el día|prostática|-|
RN-15|medicina-interna|28|F|me duele media cabeza y me molesta el ruido|me pasa cada mes, no fiebre|Migraña|no|
RN-16|medicina-interna|70|F|está ida, no sabe dónde está|orina oscura con mal olor, fiebre|Delirium;infecc;sepsis|sí|temp=38.4
RN-17|medicina-interna|43|M|un pie se me volvió negro y huele feo|diabético|pie diabético;Isquemia|sí|
RN-18|medicina-interna|33|F|se me duerme la cara y la mano por ratos|estrés en el trabajo, respira rápido|ansiedad;transitorio|-|
RN-19|medicina-interna|67|M|bajé diez kilos y tengo asco a la carne|ardor de estómago hace meses|gástrico;Cáncer|sí|
RN-20|medicina-interna|50|F|me da vueltas el cuarto al voltearme en la cama|dura segundos|posicional|-|
RN-21|cirugia-general|9|F|dolor en la panza que se le fue para el lado derecho|no quiere comer, fiebre|Apendicitis|-|temp=38.2
RN-22|cirugia-general|68|M|vómito verde y no evacúo|operado del intestino el año pasado, abdomen hinchado|Obstrucción|sí|
RN-23|cirugia-general|55|F|dolor fortísimo arriba del ombligo que atraviesa la espalda|tomó licor todo el fin de semana|Pancreatitis|-|
RN-24|cirugia-general|34|M|me cayó aceite hirviendo en el brazo|ampollas|quemadura|-|
RN-25|cirugia-general|22|M|choque en moto, le duele el lado izquierdo de la barriga|muy pálido y mareado|bazo;esplén;hemoperitoneo;abdom|sí|bp_sys=78;hr=135
RN-26|cirugia-general|62|M|dolor de barriga tremendo de repente, el abdomen está como una tabla|toma diclofenaco|perforad;Perforación|sí|
RN-27|cirugia-general|40|F|grano enorme en la nalga con materia|fiebre baja|Absceso|-|
RN-28|ginecologia_obstetricia|29|F|embarazada con la cara y manos hinchadas, dolor en la boca del estómago|veo borroso, 33 semanas|preeclampsia;HELLP|sí|pregnancy_status=embarazada;bp_sys=165;bp_dia=110
RN-29|ginecologia_obstetricia|26|F|la barriga se me puso dura y duele, boto sangre|35 semanas|Desprendimiento|sí|pregnancy_status=embarazada
RN-30|ginecologia_obstetricia|21|F|me huele feo allá abajo y me pica|flujo grisáceo|vaginosis;candidiasis|-|
RN-31|ginecologia_obstetricia|28|F|dolor abajo y fiebre, relaciones sin condón|flujo amarillo|pélvica|-|temp=38.7
RN-32|ginecologia_obstetricia|32|F|tengo fiebre y un seno rojo|estoy lactando|Mastitis|-|temp=38.8
RN-33|ginecologia_obstetricia|35|F|la regla me dura 15 días con coágulos||mioma;leiomioma;ovulatoria|-|
RN-34|pediatria|0|M|vomita con fuerza después de cada tetero|tiene hambre otra vez, está perdiendo peso|píloro|-|age_days=35
RN-35|pediatria|0|F|está amarillita|2 días de nacida, come poco|ictericia|-|age_days=2
RN-36|pediatria|2|M|respira con ruido y está ronco|gripa, tos que ladra|crup|-|
RN-37|pediatria|5|F|fiebre hace seis días y ojos rojos|labios rajados, lengua roja, brote|Kawasaki|-|temp=39.5
RN-38|pediatria|1|M|tiene un morado en el muslo y no apoya la pierna|la mamá dice que no sabe qué pasó|maltrato;fractura|sí|
RN-39|pediatria|3|F|tomó límpido de la cocina|llora y saca baba|cáustico|sí|
RN-40|pediatria|8|M|se le pone el pecho a chillar cuando corre|tos en las noches|Asma|-|
"""


def main() -> None:
    cases = []
    for row in filter(None, (line.strip() for line in (ROWS + ROWS_2 + ROWS_3).splitlines())):
        cid, module, age, sex, chief, history, expected, flagged, extra = row.split("|")
        case = {"age": int(age), "sex": sex, "chief_complaint": chief, "history_present_illness": history}
        vitals = {}
        for pair in filter(None, extra.split(";")):
            key, value = pair.split("=")
            if key in {"age_days", "age_months"}:
                case[key] = int(value)
            elif key.startswith("pregnancy"):
                case[key] = value
            else:
                vitals[key] = float(value)
        if vitals:
            case["vitals"] = vitals
        cases.append({"id": cid, "module": module, "input": case, "expected_any": expected.split(";"),
                      "red_flag": {"sí": True, "no": False, "-": None}[flagged]})
    out = Path(__file__).resolve().parents[1] / "knowledge-base" / "clinical" / "eval_lenguaje_real.json"
    out.write_text(json.dumps({"aviso": "Casos ficticios.", "cases": cases}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(cases), "viñetas")


if __name__ == "__main__":
    main()
