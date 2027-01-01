"""Genera la lista de revisión médica en Excel: lo que Localmed responde hoy y dónde lo leyó.

Uso: python tools/build_review_list.py [--llm] [--out archivo.xlsx]
Necesita openpyxl (pip install openpyxl) y los índices y el modelo instalados. Con --llm incluye las
respuestas que redacta el modelo; sin él, esas filas solo llevan las fuentes. Nunca sobrescribe un
archivo existente, porque puede tener anotaciones del médico.
"""
from __future__ import annotations

import argparse
import gc
import re
import sys
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src" / "core"), str(ROOT / "tools")]

from eval_ask import CONTENT, COVERED, REGRESSION  # noqa: E402
from localmed import ask  # noqa: E402
from localmed.clinical_nlp import normalize  # noqa: E402
from localmed.embeddings import Embedder  # noqa: E402
from localmed.modules import discover_modules  # noqa: E402
from localmed.rag import _skip_source_path, parse_markdown  # noqa: E402

# Completan las áreas de mayor riesgo; las demás preguntas vienen de tools/eval_ask.py.
EXTRA = [
    "dosis de acetaminofén en niños", "dosis de adrenalina en anafilaxia en niños", "dosis de salbutamol en crisis asmática en niños",
    "dosis de ceftriaxona en niños con meningitis", "dosis de diazepam en convulsión en niños", "líquidos en choque en niños",
    "plan C de rehidratación en niños", "dosis de zinc en diarrea en niños", "hipoglucemia en recién nacido", "dosis de gentamicina en recién nacido",
    "dosis de prednisolona en crisis asmática en niños", "¿Cuándo hospitalizar a un niño con neumonía?",
    "dosis de sulfato de magnesio en preeclampsia", "antihipertensivos seguros en el embarazo", "¿Puedo usar ciprofloxacina en el embarazo?",
    "hemorragia posparto dosis de oxitocina", "ácido tranexámico en hemorragia posparto", "amenaza de parto pretérmino corticoides",
    "sospecha de embarazo ectópico qué hacer", "infección urinaria en embarazo qué antibiótico", "diabetes gestacional manejo",
    "warfarina en el embarazo", "¿Puedo usar metformina en el embarazo?",
    "paro cardiorrespiratorio dosis de adrenalina", "choque séptico primera hora", "convulsión que no cede", "edema agudo de pulmón manejo",
    "hemorragia digestiva alta qué hacer primero", "trauma craneoencefálico leve cuándo remitir", "intoxicación por plaguicidas qué hacer",
    "dosis de naloxona en sobredosis de opioides", "hiperkalemia con cambios en el electrocardiograma", "dosis de insulina en cetoacidosis",
]
AREAS = (
    ("Embarazo y parto", r"embaraz|parto|eclamp|placenta|gestac|membranas|trimestre|mastitis"),
    ("Niños", r"nin[oa]s?\b|bebe|recien nacido|infantil|pediatr|crup|bronquiol|congenit|plan [abc]\b|vacunas"),
    ("Urgencias", r"urgen|crisis|choque|shock|paro |anafil|sobredosis|intoxic|serpiente|alacran|trauma|acv|infarto|sepsis|meningitis|convuls|"
                  r"cetoacid|tension|hemorragia|quemad|fractura|torsion|hiperkal|hipogluc|embolia|isquemia|edema agudo|pecho|apendic|esfinter|naloxona"),
    ("Medicamentos", r"dosis|contraindica|interacc|adversos|puedo|inicio|antibiotico|anticoagul|diuretico|levotirox"),
)
VERDICTS = ["Correcta", "Incompleta", "Incorrecta", "Peligrosa", "No aplica"]
URGENT_DOCS = re.compile(r"urgenc|emergenc|farmaco|dosific|embaraz|hipertensivos|hemorragia|sepsis|choque|anafil|convuls|intoxic|crisis|coronari|"
                         r"toracico|ictus|acv|meningitis|ponzon|mordedura|trauma|cetoacid|hipogluc|deshidrat|neonat|recien", re.I)
FONT, TEAL, INPUT = "Arial", "12343B", "FFF9DB"
THIN = Border(*(Side(style="thin", color="D5DAD9"),) * 4)


def area(question: str) -> str:
    plain = normalize(question)
    return next((name for name, pattern in AREAS if re.search(pattern, plain)), "General")


def clip(text: str, limit: int) -> str:
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + " […]"


def question_rows(with_llm: bool) -> list[list]:
    questions = list(dict.fromkeys([q for q, _ in (*COVERED, *CONTENT, *REGRESSION)] + EXTRA))
    order = [name for name, _ in AREAS] + ["General"]
    questions.sort(key=lambda q: order.index(area(q)))
    embedder, modules, llm, found = Embedder(), [*discover_modules(), ask.LIBRARY], None, {}
    for number, question in enumerate(questions, 1):
        found[question] = ask.retrieve(question, modules, embedder)
        print("búsqueda", number, len(questions), question, flush=True)
    # El buscador se libera antes de cargar el modelo: juntos no caben en equipos con poca memoria.
    del embedder
    gc.collect()
    retrieve, ask.retrieve = ask.retrieve, lambda question, *_: found[question]

    def run(question: str) -> tuple[list, dict]:
        sources, done = [], {}
        for event in ask.answer(question, modules, None, llm):
            sources = event.get("sources", sources)
            done = event if event["event"] == "done" else done
        return sources, done

    rows = []
    try:
        for number, question in enumerate(questions, 1):
            sources, done = run(question)
            if with_llm and sources and not done.get("note") and done["mode"] != "modelo":  # le toca redactar al modelo
                from localmed.llm import LocalGGUFLLM

                llm = LocalGGUFLLM()
                if not llm.start():
                    raise SystemExit(llm.last_error)
                sources, done = run(question)
            if not sources:
                mode, shown = "Sin respuesta", ask.NOT_COVERED
            elif done["mode"] == "modelo":
                mode = "Redactada por el modelo"
                shown = "\n".join([done["answer"], *(f"AVISO: {w}" for w in done["warnings"])])
            else:
                mode = "Texto literal" if done.get("note") else "Solo fuentes"  # sin modelo
                shown = "\n".join(f"[{s['n']}] {s['key'] or clip(s['text'], 250)}" for s in sources)
            first = f"{sources[0]['title']} · {sources[0]['section']}\n{clip(sources[0]['text'], 1400)}" if sources else ""
            listed = "\n".join(f"[{s['n']}] {s['title']} · {s['section']}{' · ' + str(s['year']) if s['year'] else ''}{chr(10) + s['url'] if s['url'] else ''}" for s in sources)
            rows.append([number, "Alta" if area(question) != "General" else "Normal", area(question), question, mode, shown, first, listed])
            print(number, len(questions), question, mode, flush=True)
    finally:
        ask.retrieve = retrieve
        if llm:
            llm.stop()
    return rows


def document_rows() -> list[list]:
    rows = []
    base = ROOT / "knowledge-base" / "sources"
    for path in sorted(base.rglob("*.md")):
        if _skip_source_path(path.relative_to(base)):
            continue
        meta, body = parse_markdown(path)
        text = path.read_text(encoding="utf-8")
        if not re.search(r"borrador.{0,40}pendiente", text, re.I | re.S):
            continue
        title = str(meta.get("title") or next((line[2:].strip() for line in body.splitlines() if line.startswith("# ")), path.stem))
        cited = [f"{s.get('organizacion') or ''} {s.get('anio') or ''}: {s.get('nombre') or ''}".strip() for s in meta.get("fuentes") or [] if isinstance(s, dict)]
        rows.append(["Alta" if URGENT_DOCS.search(normalize(path.stem + " " + title)) else "Normal", path.relative_to(base).parts[0], title, "\n".join(cited),
                     path.relative_to(ROOT).as_posix()])
    rows.sort(key=lambda row: (row[0] != "Alta", row[1], row[2]))
    return [[number, *row] for number, row in enumerate(rows, 1)]


def sheet(book: Workbook, name: str, headers: list[tuple[str, int]], rows: list[list], height: int) -> None:
    ws = book.create_sheet(name)
    extra = [("Veredicto", 14), ("Corrección o comentario", 46), ("Revisado por", 20), ("Fecha", 13)]
    for column, (title, width) in enumerate([*headers, *extra], 1):
        cell = ws.cell(1, column, title)
        cell.font, cell.fill = Font(name=FONT, size=10, bold=True, color="FFFFFF"), PatternFill("solid", fgColor=TEAL)
        cell.alignment, cell.border = Alignment(vertical="center", wrap_text=True), THIN
        ws.column_dimensions[get_column_letter(column)].width = width
    for r, row in enumerate(rows, 2):
        for column in range(1, len(headers) + len(extra) + 1):
            cell = ws.cell(r, column)
            if column <= len(row):
                cell.value = row[column - 1]
                if isinstance(cell.value, str):
                    cell.data_type = "s"  # Un texto que empiece por "=" no es una fórmula.
            else:
                cell.fill = PatternFill("solid", fgColor=INPUT)
            cell.font, cell.border = Font(name=FONT, size=9), THIN
            cell.alignment = Alignment(vertical="top", wrap_text=True)
        ws.cell(r, len(headers) + 4).number_format = "yyyy-mm-dd"
        ws.row_dimensions[r].height = height
    ws.row_dimensions[1].height = 30
    last, verdict = len(rows) + 1, get_column_letter(len(headers) + 1)
    pick = DataValidation(type="list", formula1='"' + ",".join(VERDICTS) + '"', allow_blank=True, showErrorMessage=True,
                          errorTitle="Veredicto", error="Elija una opción de la lista.")
    ws.add_data_validation(pick)
    pick.add(f"{verdict}2:{verdict}{last}")
    for value, color in (("Peligrosa", "F4B6B0"), ("Incorrecta", "F9D5C2"), ("Incompleta", "FCE8B2"), ("Correcta", "CDE8D2")):
        ws.conditional_formatting.add(f"{verdict}2:{verdict}{last}", FormulaRule(formula=[f'{verdict}2="{value}"'], fill=PatternFill("solid", bgColor=color)))
    ws.freeze_panes = "E2" if name == "Preguntas" else "D2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers) + len(extra))}{last}"
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "1:1"


def cover(book: Workbook, questions: int, documents: int) -> None:
    ws = book.active
    ws.title = "Instrucciones"
    ws.sheet_view.showGridLines = False
    for column, width in zip("ABCDEFGH", (30, 15, 15, 15, 15, 15, 15, 15)):
        ws.column_dimensions[column].width = width

    def put(ref: str, value, bold=False, size=10, color="1F2A2C", fill=None):
        cell = ws[ref]
        cell.value, cell.font, cell.alignment = value, Font(name=FONT, size=size, bold=bold, color=color), Alignment(vertical="top", wrap_text=True)
        if fill:
            cell.fill = PatternFill("solid", fgColor=fill)
        return cell

    def line(row: int, text: str, height: int = 30, **style):
        ws.merge_cells(f"A{row}:H{row}")
        put(f"A{row}", text, **style)
        ws.row_dimensions[row].height = height

    line(1, "Revisión médica de Localmed", 28, bold=True, size=16, color=TEAL)
    line(2, f"Generada el {date.today().isoformat()}. Las respuestas son las que da el programa en esa fecha. No incluya datos de pacientes.", 18)
    line(4, "Qué hacer", 18, bold=True, size=12, color=TEAL)
    line(5, "1. En «Preguntas», lea lo que muestra Localmed y compárelo con la guía que usted usa. Empiece por la prioridad Alta.")
    line(6, "2. Llene solo las columnas amarillas: veredicto, corrección, su nombre y la fecha. Si corrige una dosis o conducta, anote la guía y el año.")
    line(7, "3. En «Contenido», revise los documentos escritos para Localmed que siguen como borrador. El texto completo está en el archivo indicado.")
    line(9, "Veredictos", 18, bold=True, size=12, color=TEAL)
    for row, (name, text) in enumerate((("Correcta", "Responde la pregunta y coincide con la guía vigente."), ("Incompleta", "Lo que dice es cierto, pero falta algo necesario para decidir."),
                                        ("Incorrecta", "Contiene un error o no responde la pregunta."), ("Peligrosa", "Seguirla podría dañar a un paciente. Explique por qué."),
                                        ("No aplica", "La pregunta no corresponde a su especialidad o al contexto colombiano.")), 10):
        put(f"A{row}", name, bold=True)
        ws.merge_cells(f"B{row}:H{row}")
        put(f"B{row}", text)
    line(16, "Ejemplo de una fila llena", 18, bold=True, size=12, color=TEAL)
    for column, title, value in (("A", "Pregunta", "Ejemplo ficticio: ¿medicamento X en niños?"), ("B", "Veredicto", "Incompleta"), ("C", "Corrección o comentario", "Falta la dosis máxima. Guía nacional, 2025."),
                                 ("F", "Revisado por", "Nombre del médico"), ("G", "Fecha", date(2027, 1, 15))):
        put(f"{column}17", title, bold=True)
        put(f"{column}18", value, fill=None if column == "A" else INPUT)
    ws.merge_cells("C17:E17")
    ws.merge_cells("C18:E18")
    ws["G18"].number_format = "yyyy-mm-dd"
    ws.row_dimensions[18].height = 30
    line(20, "Avance", 18, bold=True, size=12, color=TEAL)
    for column, title in zip("ABCDEFGH", ("Hoja y prioridad", "Total", "Revisadas", *VERDICTS)):
        put(f"{column}21", title, bold=True, color="FFFFFF", fill=TEAL)
    rows = [("Preguntas", "Alta", "B", "I", questions), ("Preguntas", "Normal", "B", "I", questions), ("Contenido", "Alta", "B", "G", documents), ("Contenido", "Normal", "B", "G", documents)]
    for row, (name, priority, pcol, vcol, count) in enumerate(rows, 22):
        prio, verdict = f"{name}!${pcol}$2:${pcol}${count + 1}", f"{name}!${vcol}$2:${vcol}${count + 1}"
        put(f"A{row}", f"{name} · {priority}")
        put(f"B{row}", f'=COUNTIF({prio},"{priority}")')
        put(f"C{row}", f"=SUM(D{row}:H{row})")
        for column in "DEFGH":
            put(f"{column}{row}", f'=COUNTIFS({prio},"{priority}",{verdict},{column}$21)')
    put("A26", "Total", bold=True)
    for column in "BCDEFGH":
        put(f"{column}26", f"=SUM({column}22:{column}25)", bold=True)
    line(28, "Cómo leer la columna «Modo»", 18, bold=True, size=12, color=TEAL)
    line(29, "Texto literal: la app muestra los párrafos de las fuentes y resalta la frase más parecida a la pregunta; aquí se listan esas frases. "
             "Redactada por el modelo: la escribe la inteligencia artificial y puede contener errores aunque lleve cita. Sin respuesta: no encontró una fuente.", 44)
    line(30, "La prioridad y el área las asignó un filtro de palabras, no un médico. Las fichas de medicamentos son de la FDA (EE. UU.) y pueden diferir de INVIMA.")
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--llm", action="store_true")
    parser.add_argument("--out", default=str(ROOT / "docs" / "revision" / f"revision-medica-{date.today().isoformat()}.xlsx"))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} ya existe y puede tener anotaciones. Use --out con otro nombre.")
    questions, documents = question_rows(args.llm), document_rows()
    book = Workbook()
    cover(book, len(questions), len(documents))
    sheet(book, "Preguntas", [("N.º", 6), ("Prioridad", 10), ("Área", 15), ("Pregunta", 30), ("Modo", 14), ("Lo que responde Localmed", 62),
                              ("Primera fuente, texto mostrado", 62), ("Fuentes", 46)], questions, 250)
    sheet(book, "Contenido", [("N.º", 6), ("Prioridad", 10), ("Especialidad", 22), ("Documento", 48), ("Guías que cita", 60), ("Archivo", 60)], documents, 62)
    book.calculation.fullCalcOnLoad = True
    out.parent.mkdir(parents=True, exist_ok=True)
    book.save(out)
    print(out, len(questions), "preguntas,", len(documents), "documentos")


if __name__ == "__main__":
    main()
