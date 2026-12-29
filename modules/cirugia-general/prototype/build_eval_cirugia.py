#!/usr/bin/env python3
"""Viñetas de evaluación de Cirugía General. Casos ficticios. Pendiente de revisión médica."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "knowledge-base" / "clinical" / "eval_vignettes_cirugia.json"

BAN = ["Migraña", "NYHA"]
BAN_SC = ["nyha", "heart"]


def V(id_, age, sex, chief, hpi, include, flags=None, level=None, vitals=None, ban=None):
    inp = {"age": age, "sex": sex, "chief_complaint": chief, "history_present_illness": hpi}
    if level:
        inp["nivel_atencion"] = level
    if vitals:
        inp["vitals"] = vitals
    return {
        "id": id_,
        "module": "cirugia-general",
        "input": inp,
        "must_include": include,
        "must_not_include": ban or BAN,
        "must_not_scales": BAN_SC,
        "must_flags": flags or [],
    }


CASES = [
    V("CGN-01", 28, "M", "sospecha de apendicitis", "dolor que migro a fosa iliaca derecha, anorexia, nauseas", ["Apendicitis aguda"], level=1),
    V("CGN-02", 34, "F", "dolor en fosa iliaca derecha", "fiebre, rebote, defensa", ["Apendicitis aguda"], ["peritonismo"], level=4),
    V("CGN-03", 22, "F", "apendicitis", "dolor en fosa iliaca derecha, amenorrea, sangrado vaginal", ["Embarazo ectópico"], ["embarazo"], level=1),
    V("CGN-04", 9, "M", "dolor en fid", "vomito, fiebre, no quiere caminar", ["Apendicitis aguda"], level=2),
    V("CGN-05", 45, "M", "colico biliar", "dolor en hipocondrio derecho despues de comida grasa, sin fiebre", ["Cólico biliar"], level=1),
    V("CGN-06", 52, "F", "colecistitis", "dolor en hipocondrio derecho persistente, murphy, fiebre", ["Colecistitis aguda"], level=3),
    V("CGN-07", 68, "M", "colangitis", "fiebre, ictericia, dolor en hipocondrio derecho, hipotension", ["Colangitis aguda"], ["colangitis"], level=1, vitals={"bp_sys": 82, "hr": 118}),
    V("CGN-08", 60, "F", "dolor biliar", "ictericia, coluria, sin fiebre, dolor en hipocondrio derecho", ["Coledocolitiasis", "Colangitis aguda"], level=2),
    V("CGN-09", 41, "M", "pancreatitis", "dolor en banda, alcohol, vomito", ["Pancreatitis aguda"], level=1),
    V("CGN-10", 55, "F", "sospecha de pancreatitis", "epigastrio irradiado a la espalda, calculos, vomito", ["Pancreatitis aguda"], level=4),
    V("CGN-11", 49, "M", "dolor pancreatico", "dolor en banda, ictericia, fiebre", ["Colangitis asociada", "Pancreatitis aguda"], ["colangitis"], level=2),
    V("CGN-12", 70, "M", "pancreatitis", "dolor en banda, hipotension, orina poco", ["Pancreatitis con falla orgánica"], ["pancreatitis"], level=1, vitals={"bp_sys": 84}),
    V("CGN-13", 62, "F", "obstruccion intestinal", "cirugia previa, distension, vomito, no expulsa gases", ["Obstrucción por adherencias"], level=1),
    V("CGN-14", 58, "M", "no expulsa gases", "distension, vomito fecaloide, cirugia previa", ["Obstrucción por adherencias"], level=3),
    V("CGN-15", 74, "M", "cierre intestinal", "cambio del habito intestinal, perdida de peso, distension, no expulsa gases", ["Obstrucción por tumor de colon"], level=2),
    V("CGN-16", 66, "F", "obstruccion intestinal", "hernia dolorosa que no reduce, vomito, no expulsa gases", ["Hernia incarcerada"], ["hernia"], level=1),
    V("CGN-17", 71, "M", "ileo mecanico", "dolor desproporcionado al examen, fibrilacion auricular, distension", ["Isquemia intestinal"], level=4),
    V("CGN-18", 50, "M", "hernia inguinal", "bulto que reduce, sin dolor continuo", ["Hernia reductible"], level=1),
    V("CGN-19", 63, "M", "hernia incarcerada", "hernia que no reduce, dolorosa", ["Hernia incarcerada"], ["hernia"], level=2),
    V("CGN-20", 69, "F", "hernia estrangulada", "hernia dolorosa que no reduce, fiebre, defensa", ["Hernia estrangulada", "Hernia incarcerada"], ["hernia"], level=1),
    V("CGN-21", 47, "M", "hematemesis", "vomito con sangre, melena, ibuprofeno, mareo", ["Úlcera péptica sangrante"], ["hematemesis"], level=1),
    V("CGN-22", 59, "M", "hemorragia digestiva", "hematemesis, enfermedad hepatica conocida, ictericia", ["Sangrado variceal"], ["hematemesis"], level=4),
    V("CGN-23", 72, "F", "rectorragia", "rectorragia abundante, sin dolor, estable", ["Sangrado diverticular"], level=2),
    V("CGN-24", 64, "M", "hematoquecia", "hematoquecia con hipotension y sincope", ["Sangrado alto que se presenta como hematoquecia", "Sangrado diverticular"], ["choque"], level=1, vitals={"bp_sys": 80, "hr": 120}),
    V("CGN-25", 55, "F", "sangrado digestivo", "rectorragia escasa, cambio del habito intestinal, anemia, perdida de peso", ["Neoplasia colorrectal"], level=3),
    V("CGN-26", 38, "M", "dolor anal", "dolor al obrar, sangre al limpiarse, rectorragia escasa", ["Fisura anal", "Trombosis hemorroidal"], level=1),
    V("CGN-27", 61, "M", "diverticulitis", "dolor en fosa iliaca izquierda, fiebre, sin defensa", ["Diverticulitis no complicada"], level=1),
    V("CGN-28", 67, "F", "dolor en fosa iliaca izquierda", "fiebre, masa, no mejora", ["Diverticulitis con absceso"], level=3),
    V("CGN-29", 70, "M", "diverticulitis", "dolor en fosa iliaca izquierda, abdomen en tabla, rebote", ["Diverticulitis perforada con peritonitis"], ["peritonitis"], level=1),
    V("CGN-30", 58, "F", "diverticulitis", "cambio del habito intestinal, rectorragia, perdida de peso, dolor en fii", ["Cáncer de colon"], level=2),
    V("CGN-31", 30, "M", "trauma de abdomen", "golpe en el abdomen, hipotension, distension", ["Hemorragia intraabdominal"], ["choque"], level=1, vitals={"bp_sys": 78, "hr": 128}),
    V("CGN-32", 25, "M", "herida abdominal", "herida por arma blanca, evisceracion", ["Trauma penetrante"], ["penetrante"], level=1),
    V("CGN-33", 40, "F", "trauma abdominal", "accidente, signo del cinturon, defensa", ["Lesión de víscera hueca"], level=3),
    V("CGN-34", 22, "M", "golpe en el abdomen", "dolor de pared, hematoma de pared, estable, sin defensa", ["Contusión de pared"], level=2),
    V("CGN-35", 35, "M", "trauma de torax", "golpe en el torax, disnea, murmullo abolido", ["Neumotórax"], ["silencio"], level=1),
    V("CGN-36", 28, "M", "trauma de tórax", "disnea, murmullo abolido, hipotension, ingurgitacion yugular", ["Neumotórax a tensión"], ["choque"], level=4, vitals={"bp_sys": 76, "spo2": 86}),
    V("CGN-37", 44, "M", "trauma toracico", "herida penetrante, hipotension, ingurgitacion yugular, ruidos apagados", ["Taponamiento cardíaco"], ["choque"], level=1, vitals={"bp_sys": 70}),
    V("CGN-38", 50, "F", "golpe en el torax", "dolor al respirar, sin disnea, estable", ["Fractura costal simple"], level=2),
    V("CGN-39", 33, "M", "quemadura", "escaldadura en antebrazo, pequena, sin signos de via aerea", ["Quemadura térmica"], level=1),
    V("CGN-40", 46, "M", "quemaduras", "incendio en espacio cerrado, ronquera, vibrisas quemadas, quemadura facial", ["Quemadura con lesión de vía aérea"], ["vía aérea"], level=1),
    V("CGN-41", 29, "F", "gran quemado", "quemadura extensa, mas del 20 por ciento", ["Quemadura extensa con riesgo de choque"], ["extensa"], level=2),
    V("CGN-42", 38, "M", "quemadura electrica", "quemadura por electricidad, perdida breve de conciencia", ["Quemadura eléctrica"], level=1),
    V("CGN-43", 27, "F", "quemadura", "agresion con acido, quemadura quimica en cara", ["Quemadura química"], level=1),
    V("CGN-44", 51, "M", "quemadura", "quemadura circunferencial del antebrazo", ["Quemadura circunferencial"], level=3),
    V("CGN-45", 42, "F", "celulitis", "eritema y calor en pierna, fiebre, dolor proporcional", ["Celulitis"], level=1),
    V("CGN-46", 36, "M", "absceso de piel", "masa fluctuante con pus", ["Absceso"], level=2),
    V("CGN-47", 64, "M", "fascitis necrosante", "dolor desproporcionado, progresion rapida, ampollas, fiebre", ["Infección necrosante de tejidos blandos"], ["necrosante"], level=1),
    V("CGN-48", 57, "M", "gangrena de fournier", "dolor perineal, crepitacion, fiebre, diabetes", ["Gangrena de Fournier"], ["necrosante"], level=4),
    V("CGN-49", 48, "F", "infeccion de tejidos blandos", "celulitis rapidamente progresiva, hipotension", ["Infección necrosante de tejidos blandos"], ["choque"], level=1, vitals={"bp_sys": 82}),
    V("CGN-50", 39, "M", "absceso perianal", "dolor anal continuo, masa perianal, fiebre", ["Absceso perianal"], ["fiebre"], level=1),
    V("CGN-51", 44, "F", "fistula anal", "secrecion perianal recurrente, dolor anal", ["Fístula anal"], level=2),
    V("CGN-52", 31, "M", "dolor anal", "dolor al obrar, sangre al limpiarse", ["Fisura anal"], level=1),
    V("CGN-53", 60, "M", "dolor perianal", "dolor perineal, crepitacion, fiebre, progresion rapida", ["Gangrena de Fournier"], ["necrosante"], level=1),
    V("CGN-54", 73, "M", "pierna fria", "inicio subito, pie frio, sin pulsos, fibrilacion auricular", ["Embolia arterial"], ["pulsos"], level=1),
    V("CGN-55", 68, "F", "isquemia aguda", "miembro frio, sin pulsos, no siente el pie, no mueve los dedos", ["Embolia arterial"], ["miembro"], level=4),
    V("CGN-56", 55, "M", "isquemia de miembro", "claudicacion previa, tabaquismo, pie frio, sin pulsos", ["Trombosis sobre arteria enferma"], ["pulsos"], level=2),
    V("CGN-57", 26, "M", "pierna fria", "trauma, sin pulsos, sangrado externo", ["Lesión arterial traumática"], ["pulsos"], level=1),
    V("CGN-58", 70, "F", "ictericia obstructiva", "ictericia indolora, coluria, perdida de peso, prurito", ["Tumor periampular o de páncreas"], ["ictericia"], level=2),
    V("CGN-59", 66, "M", "cambio del habito intestinal", "rectorragia, anemia, perdida de peso", ["Cáncer colorrectal"], level=1),
    V("CGN-60", 49, "F", "nodulo mamario", "bulto en el seno nuevo", ["Nódulo mamario sospechoso"], level=1),
    V("CGN-61", 62, "M", "masa abdominal", "distension, no expulsa gases, vomito, perdida de peso", ["Obstrucción maligna", "Cáncer colorrectal"], ["obstrucción"], level=3),
    V("CGN-62", 58, "M", "valoracion preoperatoria", "cirugia programada, hipertenso, sin dolor de pecho", ["Riesgo perioperatorio bajo a moderado"], level=2),
    V("CGN-63", 71, "F", "prequirurgico", "cirugia programada, anticoagulada con warfarina", ["Anticoagulación perioperatoria"], level=1),
    V("CGN-64", 54, "M", "fiebre postoperatoria", "dia 5 despues de cirugia de colon, fiebre, taquicardia, dolor abdominal", ["Fuga anastomótica"], ["fuga"], level=1),
    V("CGN-65", 47, "F", "dolor de herida", "herida quirurgica con pus, fiebre postoperatoria", ["Infección del sitio operatorio"], level=2),
    V("CGN-66", 69, "M", "complicacion postoperatoria", "disnea subita, dolor de pantorrilla despues de cirugia, saturacion baja", ["Tromboembolismo postoperatorio"], level=3, vitals={"spo2": 88, "hr": 110}),
    V("CGN-67", 51, "M", "postoperatorio", "se abrio la herida, evisceracion", ["Dehiscencia o evisceración"], ["evisceración"], level=1),
    V("CGN-68", 43, "F", "ulcera perforada", "dolor epigastrico subito, abdomen en tabla, ibuprofeno", ["Úlcera péptica perforada"], ["tabla"], level=1),
    V("CGN-69", 77, "M", "abdomen en tabla", "dolor lumbar, masa pulsatil, hipotension", ["Aneurisma roto"], ["aneurisma"], level=1, vitals={"bp_sys": 78}),
    V("CGN-70", 61, "F", "peritonitis", "dolor desproporcionado al examen, fibrilacion auricular, luego defensa", ["Isquemia mesentérica"], level=4),
]


def main():
    OUT.write_text(
        json.dumps(
            {
                "estado": "borrador_pendiente_revision_medica",
                "modulo": "cirugia-general",
                "aviso": "Viñetas ficticias. Pendiente de revisión médica.",
                "cases": CASES,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"cases={len(CASES)} -> {OUT}")


if __name__ == "__main__":
    main()
