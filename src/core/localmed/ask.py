"""Preguntas clínicas libres respondidas con las fuentes instaladas.

Busca en todas las especialidades y en la biblioteca general, y el modelo local redacta
solo con esos fragmentos. Después se comprueba la respuesta: citas que existan y dosis o
cifras que aparezcan en las fuentes. Sin modelo, muestra los fragmentos encontrados.
"""
from __future__ import annotations

import json
import re
from typing import Any, Iterator

import numpy as np

from localmed.clinical_nlp import normalize
from localmed.embeddings import Embedder
from localmed.rag import _connect_index, index_path, search

LIBRARY = "biblioteca"
MAX_SOURCES = 4
MAX_SOURCE_CHARS = 1500
NOT_COVERED = "Las fuentes instaladas no cubren esta pregunta."
DISCLAIMER = "Borrador de apoyo generado con fuentes instaladas. Verifique la fuente antes de decidir; no reemplaza el juicio médico."

# Umbrales medidos con tools/eval_ask.py.
MIN_SEMANTIC = 0.835
MIN_COMBINED = 0.895  # semejanza + 0.10 x términos compartidos
MIN_COVERAGE = 0.5
MIN_SUPPORT = 0.6
RERANK = 10  # fragmentos que se comparan frase por frase
MAX_SENTENCES = 12

SYSTEM = f"""Eres Localmed, un asistente para médicos. Respondes en español, claro y breve.
Reglas:
1. Usa SOLO la información de las FUENTES. No agregues nada de memoria.
2. Responde solo lo que se pregunta y para la población que se pregunta (embarazo, niños, adultos).
3. Copia las dosis, cifras y unidades exactamente como están en la fuente. Si la dosis no está, dilo.
4. Si las FUENTES no responden la pregunta, escribe únicamente: {NOT_COVERED}
5. Traduce al español las fuentes en inglés. Usa viñetas cortas."""

_STOP = set(
    "para como este esta estos estas desde sobre entre cuando donde porque paciente pacientes cual cuales cuanto cuanta "
    "cuantos debo debe puedo puede hacer hago tiene tengo dar doy manejo manejar tratamiento tratar trato dosis usar uso "
    "tomar tomo recomienda recomiendan con sin del los las una unos que quien son the and medicamento".split()
)
_UNIT = r"(mg|mcg|µg|ug|g|kg|ml|l|ui|iu|unidades|units|u|meq|mmol|mmhg|%|gotas|horas|hours|h|dias|days|semanas|weeks)"
_QUANTITY = re.compile(r"(\d+(?:[.,]\d+)*)(?:\s*(?:-|–|a|to|hasta|y|o|or|and)\s*(\d+(?:[.,]\d+)*))?\s*" + _UNIT + r"(?![a-z])")
_SAME_UNIT = {"µg": "mcg", "ug": "mcg", "iu": "ui", "units": "ui", "unidades": "ui", "u": "ui", "hours": "h", "horas": "h",
              "days": "dias", "weeks": "semanas"}


# "Plan B" y "plan C" son conductas distintas: la letra no se puede perder.
_LABELLED = re.compile(r"\b(?:plan|tipo|grupo|grado) [a-z0-9]{1,2}\b")

# Lenguaje común o nombre alterno -> término de las fuentes. Se busca con ambas formas.
_SYNONYMS = tuple((re.compile(rf"\b(?:{said})\b"), term) for said, term in (
    (r"dolor(?:es)? de cabeza", "cefalea"), (r"(?:senales|signos|sintomas) de peligro|senales de alarma", "banderas rojas"),
    (r"dolor (?:de|en el) pecho", "dolor torácico síndrome coronario agudo"), (r"lumbalgia|dolor de espalda|dolor de cintura", "dolor lumbar"),
    (r"(?:perdida|falta) (?:de|del) control de (?:los )?esfinteres|no controla (?:los )?esfinteres", "cauda equina compresión medular"),
    (r"paracetamol", "acetaminofén"), (r"dipirona|novalgina", "metamizol metamizole dipyrone"), (r"adrenalina", "epinefrina"),
    (r"sobredosis", "intoxicación"), (r"derrame cerebral|trombosis cerebral|acv", "ataque cerebrovascular isquémico stroke"),
    (r"trombolisis", "alteplasa thrombolysis"), (r"crisis asmatica|ataque de asma", "exacerbación de asma"),
    (r"azucar alta", "hiperglucemia"), (r"azucar baja", "hipoglucemia"), (r"presion alta|tension alta", "hipertensión"),
    (r"crisis hipertensiva", "antihipertensivos de acción rápida emergencia hipertensiva"),
    (r"preeclampsia (?:severa|grave)", "preeclampsia criterios de severidad"),
    (r"calentura", "fiebre"), (r"falta de aire|ahogo", "disnea"), (r"rasquina|piquina", "prurito"),
    (r"suero oral", "sales de rehidratación oral"), (r"ataque al corazon", "infarto de miocardio"), (r"vomito con sangre", "hemorragia digestiva alta"),
))


def variants(question: str) -> list[str]:
    """La pregunta y, si usa términos comunes, la misma con los términos de las fuentes."""
    plain = normalize(question)
    clinical = plain
    for said, term in _SYNONYMS:
        clinical = said.sub(term, clinical)
    return [question] if clinical == plain else [question, clinical]


def _terms(text: str) -> set[str]:
    plain = normalize(text)
    return {w for w in re.findall(r"[a-z0-9]{3,}", plain) if w not in _STOP} | set(_LABELLED.findall(plain))


def coverage(question: str, text: str) -> float:
    """Proporción de términos de la pregunta presentes en el texto, tolerando terminaciones."""
    terms = _terms(question)
    if not terms:
        return 0.0
    plain = normalize(text)
    words = set(re.findall(r"[a-z0-9]{3,}", plain)) | set(_LABELLED.findall(plain))
    stems = {w[:6] for w in words}
    return sum(w in words or (len(w) >= 6 and w[:6] in stems) for w in terms) / len(terms)


_SECTION_HINTS = (("dosis", "Dosis"), ("cuanto", "Dosis"), ("contraindica", "Contraindicaciones"), ("interacc", "Interacciones"),
                  ("combinar", "Interacciones"), ("embaraz", "Embarazo"), ("gestan", "Embarazo"), ("sirve", "Indicaciones"), ("inici", "Dosis"))


def drug_hits(question: str, embedder: Embedder) -> list[dict[str, Any]]:
    """Si la pregunta nombra un medicamento, su ficha entra siempre; el buscador puede preferir otro texto."""
    asked = {w for w in re.findall(r"[a-z]{5,}", normalize(question))}
    conn = _connect_index(index_path(LIBRARY))
    try:
        named = []
        for row in conn.execute("SELECT DISTINCT doc_id, title FROM chunks WHERE doc_id LIKE 'fda-%'"):
            spanish = [w for w in re.findall(r"[a-z]{3,}", normalize(row["title"].split("(")[0])) if w not in {"acido", "sulfato", "sodio"}]
            english = re.findall(r"[a-z]{5,}", normalize(row["title"].split("(")[-1].split(")")[0]))[:1]
            matched = sum(w in asked for w in spanish)
            if matched or asked & set(english):
                # "amoxicilina" sola prefiere su ficha a la de amoxicilina con clavulanato.
                named.append((matched / max(1, len(spanish)), row["doc_id"]))
        named.sort(reverse=True)
        hits = []
        query = embedder.encode([question], kind="query")[0]
        wanted = [section for hint, section in _SECTION_HINTS if hint in normalize(question)]
        if "sobredosis" in normalize(question):  # No mostrar la dosis habitual ante una intoxicación.
            wanted = ["Advertencias"]
        for _, doc_id in [item for item in named if item[0] == named[0][0]][:2]:
            rows = conn.execute("SELECT * FROM chunks WHERE doc_id = ?", (doc_id,)).fetchall()
            scored = [(any(row["section"].startswith(w) for w in wanted), float(np.dot(query, np.frombuffer(row["embedding"], dtype=np.float32))), i)
                      for i, row in enumerate(rows)]
            for _, semantic, i in sorted(scored, key=lambda item: (-item[0], -item[1]))[:2]:
                row = rows[i]
                hits.append({"chunk_id": row["chunk_id"], "doc_id": doc_id, "title": row["title"], "section": row["section"], "text": row["text"],
                             "semantic": semantic, "metadata": json.loads(row["metadata_json"] or "{}"), "module_id": LIBRARY})
        return hits
    finally:
        conn.close()


_INTENTS = ((re.compile(r"\b(?:trat\w*|manej\w*|conducta)\b"), re.compile(r"trat|manej|conducta|terap")),
            (re.compile(r"\b(?:diagnos\w*|criterios?|clasific\w*)\b"), re.compile(r"diagnostico(?!s dif)|criterio|clasific|definicion")))


# Una guía de adultos no gestantes no debe ganar cuando preguntan por una embarazada o un niño.
_POPULATIONS = ((re.compile(r"\b(?:embaraz\w*|gestante\w*|gestacion\w*|puerper\w*|posparto)\b"), "ginecologia_obstetricia"),
                (re.compile(r"\b(?:nin[oa]s?|bebes?|lactantes?|recien nacidos?|neonat\w*|pediatric\w*)\b"), "pediatria"))


def _population_bonus(question: str, hit: dict[str, Any], module_id: str) -> float:
    """Favorece la especialidad de la población preguntada y castiga lo que no la menciona."""
    for asked, owner in _POPULATIONS:
        if asked.search(normalize(question)):
            if module_id == owner:
                return 0.04
            if not asked.search(normalize(f"{hit['title']} {hit['section']}")):
                return -0.03
    return 0.0


def _intent_bonus(question: str, section: str) -> float:
    """Si preguntan por el tratamiento, la sección de tratamiento va antes que la de criterios."""
    asked, heading = normalize(question), normalize(section)
    labels = set(_LABELLED.findall(asked))
    if labels and labels & set(_LABELLED.findall(heading)):
        return 0.04
    return 0.02 if any(q.search(asked) and s.search(heading) for q, s in _INTENTS) else 0.0


def _has_content(hit: dict[str, Any]) -> bool:
    """Falso si el fragmento es solo un título o el aviso de borrador: ocuparía el puesto de uno útil."""
    headings = {hit["title"].strip(), hit["section"].strip()}
    lines = [line.strip() for line in hit["text"].splitlines()]
    return sum(len(line) for line in lines if line not in headings and not line.startswith(("#", ">"))) >= 40


def _table_lines(rows: list[str]) -> list[str]:
    """Filas de una tabla como "Ojos: 0: Normales; 1: Hundidos", para no perder a qué columna pertenece cada dato."""
    cells = [[cell.strip() for cell in row.strip().strip("|").split("|")] for row in rows]
    divider = re.compile(r":?-{2,}:?")
    if len(cells) < 2 or not all(divider.fullmatch(cell) for cell in cells[1]):
        return [" · ".join(cell for cell in row if cell) for row in cells if not all(divider.fullmatch(cell) for cell in row)]
    header = cells[0]
    lines = []
    for row in cells[2:]:
        if len(row) != len(header):
            lines.append(" · ".join(cell for cell in row if cell))
        else:
            lines.append(f"• {row[0]}: " + "; ".join(f"{name}: {cell}" if name else cell for name, cell in zip(header[1:], row[1:]) if cell))
    return lines


def plain_text(text: str, title: str = "", section: str = "") -> str:
    """Texto de la fuente sin símbolos de formato. No cambia palabras, cifras ni unidades."""
    lines: list[str] = []
    table: list[str] = []
    for raw in [*text.splitlines(), ""]:
        if raw.strip().startswith("|"):
            table.append(raw)
            continue
        if table:
            lines += _table_lines(table)
            table = []
        # "> 1. texto" es una cita; "> 2 mm" es un mayor que y se conserva.
        line = re.sub(r"^\s*(?:#{1,6}|>(?!\s*\d+(?!\.\s)))\s+", "", raw)
        line = re.sub(r"^(\s*)[-*]\s+", r"\1• ", line)
        lines.append(line.rstrip())
    out = "\n".join(lines)
    out = re.sub(r"\*\*(.+?)\*\*", r"\1", out, flags=re.S)
    out = re.sub(r"(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])", r"\1", out).replace("`", "")
    out = re.sub(r"(?<!\.)\.\.(?!\.)", ".", out)
    # Nombres internos del catálogo.
    out = out.replace("workup lab:", "Laboratorio:").replace("workup imaging:", "Imágenes:")
    out = re.sub(r"\blevel[1-4]: ", "", out)
    # El título y la sección ya aparecen en el encabezado de la fuente.
    rows, skip = out.split("\n"), {plain.strip() for plain in (title, section) if plain.strip()}
    while rows and (not rows[0].strip() or rows[0].strip() in skip):
        rows.pop(0)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(rows)).strip()


def _plain(hit: dict[str, Any]) -> str:
    return plain_text(hit["text"], hit["title"], hit["section"])


def _sentences(text: str, question: str) -> list[str]:
    parts = re.split(r"\n+|(?<=[.;?])\s+|\s•\s", text)
    parts = [part.strip() for part in parts if len(part.strip()) >= 25]
    return sorted(parts, key=lambda part: -coverage(question, part))[:MAX_SENTENCES]


_SENTENCE_END = re.compile(r"(?<!\bej)(?<!\bdr)(?<!\bvs)(?<!\bmáx)[.?](?=\s+[A-ZÁÉÍÓÚÑ¿•]|\s*$)|\s(?=•\s)")


def _whole(text: str, sentence: str) -> str:
    """Extiende el resaltado hasta el final real de la frase.

    "Labetalol IV (ej." sin "evitar en asma severa)" escondería la contraindicación.
    """
    start = text.find(sentence)
    if start < 0:
        return sentence
    end = start + len(sentence)
    line_end = text.find("\n", end)
    rest = text[end : line_end if line_end >= 0 else len(text)]
    if not rest.strip() or _SENTENCE_END.search(text[max(start, end - 6) : end] + rest[:3]):
        return sentence
    stop = _SENTENCE_END.search(rest)
    return text[start : end + (stop.end() if stop else len(rest))].strip()


def _rerank(question: str, hits: list[dict[str, Any]], embedder: Embedder) -> list[dict[str, Any]]:
    """Reordena los mejores según su frase más parecida a la pregunta.

    Un bloque que trata varios temas pierde frente a otro que solo menciona el asunto, aunque
    contenga la respuesta: la guía de dengue quedaba fuera así.
    """
    hits = sorted(hits, key=lambda item: item["score"], reverse=True)
    if not embedder.semantic:
        return hits
    head = hits[:RERANK]
    owners, texts = [], []
    for i, hit in enumerate(head):
        for sentence in _sentences(_plain(hit), question):
            owners.append(i)
            texts.append(f"{hit['title']}. {sentence}")
    if not texts:
        return hits
    queries = embedder.encode(variants(question), kind="query")
    best, key = [0.0] * len(head), [""] * len(head)
    labels = set(_LABELLED.findall(normalize(question)))
    for i, text, value in zip(owners, texts, (embedder.encode(texts, kind="passage") @ queries.T).max(axis=1)):
        if labels:  # Plan B nunca debe resaltar la frase del plan C.
            found = set(_LABELLED.findall(normalize(text)))
            value += 0.04 if labels & found else -0.04 if found else 0.0
        if value > best[i]:
            best[i], key[i] = float(value), text[len(head[i]["title"]) + 2 :]
    for hit, value, sentence in zip(head, best, key):
        hit["score"] = round(hit["score"] - hit["semantic"] + max(hit["semantic"], value), 4)
        hit["key"] = _whole(_plain(hit), sentence) if sentence else ""
    return sorted(head, key=lambda item: item["score"], reverse=True) + hits[RERANK:]


def retrieve(question: str, module_ids: list[str], embedder: Embedder, limit: int = MAX_SOURCES) -> list[dict[str, Any]]:
    """Mejores fragmentos de todos los módulos, con un puntaje comparable entre índices."""
    hits: dict[str, dict[str, Any]] = {}
    asked = variants(question)
    for module_id, query in [(module_id, query) for module_id in module_ids for query in asked]:
        for hit in search(module_id, query, limit=12, embedder=embedder, per_doc=8):
            if not _has_content(hit):
                continue
            covered = coverage(query, f"{hit['title']} {hit['section']} {hit['text']}")
            if embedder.semantic:
                relevant = hit["semantic"] >= MIN_SEMANTIC and hit["semantic"] + 0.10 * covered >= MIN_COMBINED
            else:
                relevant = covered >= MIN_COVERAGE
            if not relevant:
                continue
            score = (hit["semantic"] + 0.10 * covered) if embedder.semantic else covered + 0.1 * hit["semantic"]
            # A igual pertinencia, guía o ficha antes que material educativo para pacientes.
            if hit["metadata"].get("tipo") == "educativo":
                score -= 0.03
            if normalize(hit["section"]).startswith(("escalas", "fuente")):
                score -= 0.03
            score += _intent_bonus(question, hit["section"]) + _population_bonus(question, hit, module_id)
            # "Crisis de gota" es el tema de "Gota", no de un texto que menciona la gota gruesa.
            if _terms(query) & set(re.findall(r"[a-z0-9]{4,}", normalize(hit["title"]))):
                score += 0.02
            if hit["chunk_id"] in hits and hits[hit["chunk_id"]]["score"] >= score:
                continue
            hits[hit["chunk_id"]] = {**hit, "module_id": module_id, "score": round(score, 4), "coverage": round(covered, 2)}
    picked: list[dict[str, Any]] = []
    if LIBRARY in module_ids:
        poisoned = re.search(r"sobredosis|intoxic|envenen", normalize(question))
        labels = [{**hit, "score": 1.0} for hit in drug_hits(" ".join(asked), embedder)[: 1 if poisoned else limit - 2]]
        keys = {hit["chunk_id"]: hit.get("key", "") for hit in _rerank(question, [dict(hit) for hit in labels], embedder)}
        for hit in labels:
            hit["key"] = keys[hit["chunk_id"]]
            hits.pop(hit["chunk_id"], None)
            picked.append({**hit, "score": 1.0, "coverage": round(coverage(question, hit["title"] + " " + hit["text"]), 2)})
    per_doc: dict[str, int] = {}
    for hit in _rerank(question, list(hits.values()), embedder):
        if per_doc.get(hit["doc_id"], 0) < 2 and len(picked) < limit:
            per_doc[hit["doc_id"]] = per_doc.get(hit["doc_id"], 0) + 1
            picked.append(hit)
    if picked and picked[0]["score"] == 1.0 and len(_terms(question)) >= 2:
        # "Sulfato de magnesio en preeclampsia": la guía que trata ambas cosas va antes que la ficha general.
        picked.sort(key=lambda hit: not (hit["module_id"] != LIBRARY and hit["coverage"] >= 1.0))
    return picked


def public_sources(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for number, hit in enumerate(hits, 1):
        meta = hit["metadata"]
        url = meta.get("url") or next((s.get("url") for s in meta.get("fuentes") or [] if isinstance(s, dict) and s.get("url")), None)
        out.append({
            "n": number, "title": hit["title"].replace("`", ""), "section": hit["section"].replace("`", ""), "text": _plain(hit), "key": hit.get("key") or "", "module_id": hit["module_id"],
            "url": url if str(url or "").startswith("http") else None, "year": meta.get("anio"), "kind": meta.get("tipo"),
        })
    return out


# En pruebas, el modelo de 1.5B dijo que losartán "se puede usar" en el embarazo y dio una dosis
# por toma como máxima diaria, sin que ningún control automático lo detectara con certeza. El de 3B
# inventó, con cita y sin aviso, una indicación de insulina en bolo: por eso también tratamiento y urgencias.
_LITERAL = re.compile(
    r"\b(?:dosis|dosific\w*|posolog\w*|mg|mcg|miligramos|cuant[oa]s?|puedo|puede|podria|debo|seguro|contraindica\w*|interacc\w*|"
    r"combinar|mezclar|medicamentos?|farmacos?|antibioticos?|efectos? (?:adversos?|secundarios?)|ajust\w*|infusion|"
    r"trat(?:a|ar|o|amiento\w*)|manej\w*|terapia\w*|esquemas?|conducta|hago|hacer|plan [abc]|urgen\w*|emergen\w*|crisis|shock|choque|"
    r"alarma|peligro|grave\w*|hospitaliz\w*|remit\w*|intub\w*|reanim\w*|intoxic\w*|sobredosis)\b")
# El modelo solo redacta preguntas descriptivas; lo que no se reconoce como tal va literal.
_DESCRIPTIVE = re.compile(r"\b(?:que es|que son|sintomas?|causas?|por que (?:ocurre|se produce)|diagnos\w*|definicion|factores de riesgo)\b")
LITERAL_NOTE = ("En preguntas sobre medicamentos, tratamiento, urgencias y conducta se muestra el texto literal de las fuentes, con la frase más "
                "relacionada resaltada: el modelo local puede invertir una contraindicación o inventar una indicación.")


def needs_literal(question: str, sources: list[dict[str, Any]]) -> bool:
    plain = normalize(question)
    return not _DESCRIPTIVE.search(plain) or bool(_LITERAL.search(plain)) or any(s["kind"] == "ficha" for s in sources[:1])


def build_messages(question: str, sources: list[dict[str, Any]]) -> list[dict[str, str]]:
    blocks = [f"[{s['n']}] {s['title']} — {s['section']}\n{s['text'][:MAX_SOURCE_CHARS]}" for s in sources]
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": "FUENTES:\n\n" + "\n\n".join(blocks) + f"\n\nPREGUNTA: {question}\n\nRESPUESTA:"},
    ]


def _quantities(text: str) -> set[tuple[str, str]]:
    found = set()
    plain = re.sub(r"\[\d+\]", " ", text.lower().replace("días", "dias"))
    for first, second, unit in _QUANTITY.findall(plain):
        for number in (first, second):
            if number:
                # 1,000 y 1.000 son miles; 0,5 y 0.5 son decimales.
                number = re.sub(r"[.,](?=\d{3}(?!\d))", "", number) if not number.startswith("0") else number
                found.add((number.replace(",", "."), _SAME_UNIT.get(unit, unit)))
    return found


def _support(line: str, text: str) -> float:
    terms = _terms(line)
    return coverage(line, text) if len(terms) >= 2 else 0.0


def cite(answer: str, sources: list[dict[str, Any]]) -> str:
    """Pone en cada frase la fuente que más comparte con ella, o [?] si ninguna la respalda.

    Los modelos pequeños olvidan citar o citan al azar, así que las citas no se dejan en sus manos.
    """
    out = []
    for line in answer.splitlines():
        body = re.sub(r"\s*\[(?:\d+(?:\s*,\s*\d+)*|\?)\]", "", line).rstrip()
        is_heading = body.rstrip("* ").endswith(":") or body.lstrip().startswith("#")
        if is_heading or len(_terms(body)) < 2 or normalize(NOT_COVERED).rstrip(".") in normalize(body):
            out.append(body)
            continue
        scored = sorted(((_support(body, f"{s['title']} {s['section']} {s['text']}"), -s["n"]) for s in sources), reverse=True)
        best, number = scored[0]
        out.append(f"{body} [{-number}]" if best >= MIN_SUPPORT else f"{body} [?]")
    return "\n".join(out)


def check_answer(answer: str, sources: list[dict[str, Any]]) -> list[str]:
    """Avisos sobre lo que la respuesta afirma y las fuentes no respaldan."""
    warnings = []
    cited = {int(n) for n in re.findall(r"\[(\d+)\]", answer)}
    if not cited:
        warnings.append("La respuesta no cita ninguna fuente. No la use sin comprobarla.")
    if "[?]" in answer:
        warnings.append("Las frases marcadas con [?] no se pudieron relacionar con una fuente. Puede ser una traducción o un error del modelo: compruébelas.")
    known = _quantities(" \n ".join(s["text"] for s in sources))
    unknown = sorted(_quantities(answer) - known)
    if unknown:
        warnings.append("Cifras que no aparecen en las fuentes, posible error del modelo: " + ", ".join(f"{n} {u}" for n, u in unknown) + ".")
    return warnings


UNCITED_NOTE = "Ninguna frase del modelo local se pudo relacionar con las fuentes y su respuesta se descartó. Lea directamente las fuentes."
LOOP_NOTE = "El modelo local empezó a repetirse y su respuesta se descartó. Lea directamente las fuentes."


def _is_looping(text: str) -> bool:
    """Los modelos pequeños a veces repiten la misma línea sin fin."""
    lines = [re.sub(r"^[\W\d]+", "", normalize(line)).strip() for line in text.splitlines()]
    lines = [line for line in lines if len(line) >= 15]
    return len(lines) - len(set(lines)) >= 2


def answer(question: str, module_ids: list[str], embedder: Embedder, llm: Any | None) -> Iterator[dict[str, Any]]:
    yield {"event": "status", "message": "Buscando en las fuentes instaladas…"}
    sources = public_sources(retrieve(question, module_ids, embedder))
    yield {"event": "sources", "sources": sources}
    done = {"event": "done", "covered": bool(sources), "warnings": [], "answer": "", "mode": "fragmentos", "disclaimer": DISCLAIMER}
    if not sources:
        yield {**done, "answer": NOT_COVERED}
        return
    if needs_literal(question, sources):
        yield {**done, "note": LITERAL_NOTE}
        return
    if llm is None:
        yield done
        return
    yield {"event": "status", "message": "Redactando con el modelo local…"}
    parts = []
    for token in llm.stream_chat(build_messages(question, sources), temperature=0.1, max_tokens=700):
        parts.append(token)
        yield {"event": "token", "text": token}
        if "\n" in token and _is_looping("".join(parts).rpartition("\n")[0]):
            break
    text = "".join(parts).strip()
    if _is_looping(text):
        yield {**done, "note": LOOP_NOTE}
        return
    refused = normalize(NOT_COVERED).rstrip(".") in normalize(text)
    if refused and len(text) > len(NOT_COVERED) + 40:
        refused = False
    if not refused:
        text = cite(text, sources)
        if not re.search(r"\[\d+\]", text):
            yield {**done, "note": UNCITED_NOTE}
            return
    yield {**done, "answer": text, "mode": "modelo", "covered": bool(text) and not refused,
           "warnings": [] if refused else check_answer(text, sources)}
