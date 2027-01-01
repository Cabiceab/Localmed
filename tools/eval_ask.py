"""Evalúa las preguntas libres con los índices y el modelo instalados.

Uso: python tools/eval_ask.py [--llm N] [--verbose]
Mide si la fuente correcta aparece entre las recuperadas y si se rechaza lo que no está
cubierto. Con --llm N además redacta las primeras N respuestas para leerlas.
No es una validación clínica.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "core"))

from localmed import ask  # noqa: E402
from localmed.clinical_nlp import normalize  # noqa: E402
from localmed.embeddings import Embedder  # noqa: E402
from localmed.modules import discover_modules  # noqa: E402

# pregunta -> alguna de estas palabras debe estar en el título o texto de una fuente recuperada
COVERED = [
    ("¿Cómo manejo una crisis hipertensiva en el embarazo?", "labetalol|preeclampsia"),
    ("¿Cuál es la dosis de amoxicilina en niños?", "ficha:amoxicilina"),
    ("¿Qué contraindicaciones tiene la metformina?", "ficha:metformina"),
    ("¿Cómo se trata la anafilaxia?", "adrenalina|epinefrina"),
    ("dosis máxima de acetaminofén al día", "ficha:acetaminof"),
    ("signos de alarma del dengue", "hepatomegalia|sangrado de mucosas"),
    ("¿Cuándo pido TAC de cráneo en trauma?", "craneo|canadian"),
    ("tratamiento de la cetoacidosis diabética", "cetoacidosis"),
    ("¿Se puede usar losartán en el embarazo?", "ficha:losartan"),
    ("¿Qué es la enfermedad celíaca y cómo se diagnostica?", "celiac"),
    ("síntomas de la psoriasis", "psoriasis"),
    ("interacciones de la warfarina", "ficha:warfarina"),
    ("manejo de la hemorragia posparto", "oxitocina|posparto"),
    ("criterios para apendicitis aguda", "apendic|appendic"),
    ("¿Qué antibiótico uso en neumonía adquirida en la comunidad?", "neumonia"),
    ("bebé con ictericia, cuándo preocuparse", "ictericia|bilirrubina"),
    ("¿Cómo se diagnostica el glaucoma?", "glaucoma"),
    ("efectos de la enfermedad de Parkinson", "parkinson"),
    ("¿Cómo inicio levotiroxina en hipotiroidismo?", "levotiroxina"),
    ("vacunas del esquema a los 2 meses", "pentavalente|vacun"),
    ("dosis de enoxaparina en falla renal", "ficha:enoxaparina"),
    ("tratamiento de la escabiosis o sarna", "sarna|permetrina|escabi"),
    ("depresión posparto", "depresion"),
    ("¿Qué hago ante una mordedura de serpiente?", "serpiente|ofid|snake"),
]
# La respuesta concreta, no solo el tema, debe estar en las fuentes. Medidas aparte y sin ajustar con ellas.
CONTENT = [
    ("¿Cuáles son los signos de alarma en dengue?", "hepatomegalia|sangrado de mucosas"),
    ("paciente con dengue, qué signos obligan a hospitalizar", "hepatomegalia|sangrado de mucosas"),
    ("tratamiento de la cetoacidosis diabética en adultos", "pilares terapeuticos"),
    ("criterios de sepsis qSOFA", "22"),
    ("¿Cómo se clasifica la gravedad de la cetoacidosis?", "7.24|7,24"),
    ("signos de preeclampsia severa", "160"),
    ("¿Cuándo sospechar isquemia mesentérica?", "desproporcionado"),
    ("tratamiento inicial de la anafilaxia en niños", "0,01|0.01"),
]
# Regresión: cada grupo se midió una vez sin haberlo visto (26/36, 27/30 y 19/20) y luego sirvió para corregir.
# Para una cifra honesta, escriba preguntas nuevas antes de medir.
REGRESSION = [
    ("dosis de dipirona", "mg por dosis"),
    ("¿Cómo se trata la crisis asmática en urgencias?", "salbutamol"),
    ("criterios de Ottawa para tobillo", "maleol"),
    ("¿Cuándo dar antibiótico en otitis media en niños?", "amoxicilina"),
    ("manejo inicial del infarto con elevación del ST", "reperfus|angioplast|trombol|fibrinol"),
    ("signos de alarma en el embarazo", "sangrado"),
    ("convulsión febril en niño qué hacer", "febril"),
    ("tratamiento de la infección urinaria en embarazada", "bacteriuria|urocultivo"),
    ("¿Cómo manejo la hiperkalemia?", "gluconato|calcio"),
    ("paciente con ACV, ventana para trombólisis", "4.5|4,5"),
    ("dolor de cabeza señales de peligro", "cefalea"),
    ("esquema de tratamiento de tuberculosis", "isoniazida|rifampicina"),
    ("tratamiento de malaria vivax", "primaquina|cloroquina"),
    ("¿Cómo diagnostico diabetes gestacional?", "75 g|92"),
    ("placenta previa manejo", "placenta"),
    ("torsión testicular tiempo", "6 horas"),
    ("¿Cuándo intubar un paciente con trauma?", "glasgow"),
    ("quemadura cálculo de líquidos", "parkland|ml/kg"),
    ("colecistitis aguda criterios de Tokio", "murphy"),
    ("deshidratación en niños plan B", "75 ml|sales"),
    ("sospecha de meningitis qué hacer primero", "ceftriaxona|puncion"),
    ("hipoglucemia severa manejo", "dextrosa|glucagon|glucosa"),
    ("efectos adversos del enalapril", "ficha:enalapril"),
    ("dosis de ibuprofeno en niños", "ibuprofeno"),
    ("hemorragia digestiva alta manejo", "endoscop"),
    ("embolia pulmonar escala de Wells", "wells"),
    ("neumotórax a tensión", "descompres"),
    ("intoxicación por organofosforados", "atropina"),
    ("picadura de alacrán", "alacran|escorpi"),
    ("crisis de gota tratamiento", "colchicina"),
    ("anemia ferropénica tratamiento", "hierro"),
    ("sífilis en el embarazo", "penicilina"),
    ("sobredosis de paracetamol", "acetilcisteina"),
    ("cólico renal manejo", "aine|diclofenaco|litiasis"),
    ("pancreatitis aguda diagnóstico", "lipasa"),
    ("leptospirosis", "leptospir"),
    ("¿Cómo trato una fractura abierta?", "antibiotic|cefazolina"),
    ("recién nacido con fiebre qué hago", "sepsis|remi"),
    ("escala de coma de Glasgow para qué sirve", "glasgow"),
    ("¿Qué es el síndrome nefrótico?", "nefrot"),
    ("signos de deshidratación grave en un bebé", "ojos hundidos|pliegue|letarg"),
    ("sangrado en el primer trimestre", "ectopico|aborto"),
    ("tratamiento de la hipertensión en diabéticos", "presion|hipertens"),
    ("¿Cómo se trata la candidiasis vaginal?", "fluconazol|clotrimazol|azol"),
    ("dosis de ceftriaxona", "ficha:ceftriaxona"),
    ("dolor de pecho que se va al brazo", "coronari|infarto"),
    ("¿Puedo dar ibuprofeno a una embarazada?", "ficha:ibuprofeno"),
    ("niño que se tragó una pila", "pila|bateria|cuerpo extrano"),
    ("ojo rojo cuándo remitir", "ojo rojo|agudeza"),
    ("parálisis facial", "bell|facial"),
    ("¿Qué vacunas necesita una embarazada?", "tdap|influenza|tetanos"),
    ("lumbalgia banderas rojas", "cauda|lumb"),
    ("tromboprofilaxis en cirugía", "heparina|enoxaparina"),
    ("sangrado por anticoagulantes cómo revertir", "vitamina k|protrombina|revers"),
    ("insulina glargina dosis inicial", "ficha:insulina glargina"),
    ("trastorno bipolar síntomas", "bipolar"),
    ("¿Cómo tratar el acné?", "acne"),
    ("apnea del sueño diagnóstico", "apnea"),
    ("sospecha de maltrato infantil", "maltrato"),
    ("neumonía en niños signos de gravedad", "tiraje|neumonia"),
    ("hipotiroidismo congénito tamizaje", "tsh|hipotiroid"),
    ("ruptura prematura de membranas", "membranas"),
    ("úlcera de pie diabético", "pie diabetic"),
    ("obstrucción intestinal manejo", "obstruccion"),
    ("absceso de piel drenaje", "drenaje|incision"),
    ("insuficiencia cardiaca descompensada diurético", "furosemida|diuretic"),
    ("cetoacidosis en niño primeras horas", "liquidos|ringer|salina"),
    ("dolor de pecho opresivo con sudoración", "coronari|infarto"),
    ("¿Cómo se trata la mastitis?", "mastitis"),
    ("bronquiolitis manejo", "bronquiolitis"),
    ("gastroenteritis plan A en casa", "plan a"),
    ("dosis de metronidazol", "ficha:metronidazol"),
    ("¿Qué es la fibrilación auricular?", "fibrilacion"),
    ("trauma abdominal FAST", "fast"),
    ("tos de más de 15 días", "tuberculosis"),
    ("¿Puedo usar enalapril en embarazo?", "ficha:enalapril"),
    ("crup laríngeo", "crup"),
    ("dolor de espalda con pérdida de control de esfínteres", "cauda|medular"),
    ("trombosis venosa profunda diagnóstico", "doppler|dimero"),
    ("eclampsia convulsión qué dar", "magnesio"),
    ("amenorrea estudio", "prolactina|embarazo"),
    ("sobredosis de opioides", "naloxona"),
    ("osteoporosis tratamiento", "osteopor"),
    ("signos de sepsis en adulto", "qsofa|sofa|lactato"),
    ("varicela en niños", "varicela"),
    ("vértigo", "vertigo"),
]
NOT_COVERED = [
    "¿Quién ganó el mundial de fútbol de 1998?", "receta para hacer arepas de queso", "¿Cómo cambio el aceite de un carro?",
    "capital de Mongolia", "escríbeme un poema sobre el mar", "¿Cuánto vale el dólar hoy?", "¿Cómo programar en Python un bucle?",
    "mejores hoteles en Cartagena", "¿Cómo declaro renta en Colombia?", "historia de la segunda guerra mundial",
    "¿Cómo arreglo una gotera en el techo?",
    "mejor celular de 2026",
    "resultados de la champions",
    "¿Cuánto cuesta un tiquete a Madrid?",
    "cómo sembrar tomates",
    "quién es el presidente de Francia",
    "tutorial de excel tablas dinámicas",
    "cómo sacar el pasaporte",
    "letra de una canción de Shakira",
    "problema de matemáticas ecuación cuadrática",
    "¿Cómo hago una hoja de vida?",
    "precio de la gasolina en Bogotá",
    "cómo jugar ajedrez",
    "película ganadora del Oscar",
    "reparar la pantalla del computador",
    "cuántos habitantes tiene Brasil",
    "cómo entrenar a un perro",
    "receta de torta de chocolate",
    "horario del metro de Medellín",
    "qué es la inflación",
]


def expected_found(hits: list[dict], expected: str) -> bool:
    wanted = expected.removeprefix("ficha:").split("|")
    pool = [h for h in hits if h["metadata"].get("tipo") == "ficha"] if expected.startswith("ficha:") else hits
    return any(w in normalize(h["title"] + " " + ("" if expected.startswith("ficha:") else h["text"])) for h in pool for w in wanted)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--llm", type=int, default=0)
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--part", default="1/1", help="medir solo una parte, para repartir el trabajo: 1/3, 2/3, 3/3")
    args = parser.parse_args()
    part, parts = (int(n) for n in args.part.split("/"))
    for group in (COVERED, CONTENT, REGRESSION, NOT_COVERED):
        group[:] = group[part - 1 :: parts]
    sys.stdout.reconfigure(encoding="utf-8")
    modules = [*discover_modules(), ask.LIBRARY]
    embedder = Embedder()
    ask.search(ask.LIBRARY, "calentamiento", embedder=embedder)
    started, ok, refused = time.time(), 0, 0
    for question, expected in COVERED:
        hits = ask.retrieve(question, modules, embedder)
        good = expected_found(hits, expected)
        ok += good
        if args.verbose or not good:
            print("OK " if good else "MAL", question, [(h["title"][:40], round(h["semantic"], 3), h["coverage"]) for h in hits])
    content = 0
    for question, expected in CONTENT:
        hits = ask.retrieve(question, modules, embedder)
        good = expected_found(hits, expected)
        content += good
        if args.verbose or not good:
            print("OK " if good else "MAL", question, [(h["title"][:40], h["section"][:25], h["score"]) for h in hits])
    regression = 0
    for question, expected in REGRESSION:
        hits = ask.retrieve(question, modules, embedder)
        good = expected_found(hits, expected)
        regression += good
        if args.verbose or not good:
            print("OK " if good else "MAL", question, [(h["title"][:40], h["section"][:25], h["score"]) for h in hits])
    for question in NOT_COVERED:
        hits = ask.retrieve(question, modules, embedder)
        refused += not hits
        if args.verbose or hits:
            print("OK " if not hits else "MAL", question, [(h["title"][:40], round(h["semantic"], 3), h["coverage"]) for h in hits])
    seconds = (time.time() - started) / (len(COVERED) + len(CONTENT) + len(REGRESSION) + len(NOT_COVERED))
    print(f"{embedder.retrieval_mode}: fuente correcta {ok}/{len(COVERED)}, respuesta en las fuentes {content}/{len(CONTENT)}, regresión {regression}/{len(REGRESSION)}, rechazadas {refused}/{len(NOT_COVERED)}, {seconds:.2f} s por búsqueda")
    if args.llm:
        from localmed.llm import LocalGGUFLLM

        llm = LocalGGUFLLM()
        if not llm.start():
            raise SystemExit(llm.last_error)
        try:
            for question, _ in COVERED[: args.llm]:
                started = time.time()
                *_, last = ask.answer(question, modules, embedder, llm)
                print(f"\n### {question} ({time.time() - started:.0f} s)\n{last['answer']}\nAVISOS: {last['warnings']}", flush=True)
        finally:
            llm.stop()


if __name__ == "__main__":
    main()
