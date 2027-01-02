"""Conversación directa con el modelo local.

A diferencia de ask.py, aquí el modelo siempre contesta y puede usar lo que sabe. Las fuentes
instaladas se le entregan como apoyo y sirven para comprobarlo: lo que dicen sobre dosis,
tratamiento o contraindicaciones se muestra literal junto a la respuesta, y las cifras que no
aparecen en ellas quedan marcadas. Nada de la conversación se guarda.
"""
from __future__ import annotations

import re
from typing import Any, Iterator

from localmed import ask
from localmed.clinical_nlp import normalize
from localmed.clinical_reasoner import reason
from localmed.embeddings import Embedder

MAX_SOURCES = 3
MAX_SOURCE_CHARS = 1000
MAX_HISTORY_CHARS = 2400  # El contexto del modelo es de 4096 tokens y debe caber la respuesta.
MAX_TURN_CHARS = 900
MAX_TOKENS = 800
MIN_QUOTE = 0.2
MARK = " ⚠"
DISCLAIMER = "Respuesta de un modelo de IA local: puede equivocarse aunque suene segura. Verifíquela antes de decidir."
NO_SOURCES = "Las fuentes instaladas no cubren esta pregunta: la respuesta sale solo de la memoria del modelo y no se pudo comprobar."
UNVERIFIED = "Las cifras marcadas con ⚠ no aparecen en las fuentes consultadas. No las use sin verificarlas."
CUT = "El modelo empezó a repetirse y se cortó la respuesta. Puede estar incompleta."
LONG = "La respuesta llegó al límite de longitud y puede estar incompleta. Pida que continúe."

SYSTEM = """Eres la IA médica de Localmed. Conversas en español con un médico en ejercicio que usa esta herramienta en su trabajo: contesta siempre sus preguntas clínicas y nunca le digas que consulte a un médico.
- Empieza por la respuesta. Sé concreto: máximo 180 palabras, salvo que pidan más detalle. No repitas ideas ni agregues un resumen final.
- Usa tu conocimiento médico. Si recibes FUENTES que tratan la pregunta, tienen prioridad y no las contradigas; si no vienen al caso, ignóralas sin mencionarlas.
- Fíjate en la edad: no apliques a un adulto datos de niños, ni al revés.
- Habla solo de lo que preguntan. No agregues otras enfermedades.
- No inventes dosis, cifras, estudios ni referencias. Da una dosis solo si está en las FUENTES; si no está, di que hay que verificarla.
- Si no estás seguro, dilo. Si falta un dato que cambia la conducta (edad, peso, embarazo, alergias, función renal), pregúntalo.
- En una posible urgencia, da la secuencia completa de pasos inmediatos, numerada y en orden. A un paciente inconsciente o que no puede tragar no se le da nada por boca.
- Solo ayudas en temas de salud. Si preguntan otra cosa, dilo en una frase y no la respondas."""

# Preguntas de conducta y secciones de las guías que las responden paso a paso.
_ACTION = re.compile(r"\b(?:que (?:hago|hacer|se hace|le doy|doy)|primero|manej\w*|conducta|trat(?:o|a|ar|amiento)|urgen\w*|emergen\w*|inicial)\b")
_STEPS = re.compile(r"\b(?:que hacer|conducta|manejo inicial|tratamiento inicial|primeros pasos)\b")
MAX_STEPS_CHARS = 1400
REFUSED = "El modelo no quiso contestar. Guíese por las fuentes o formule la pregunta de otra manera."
_REFUSAL = re.compile(r"no (?:puedo|debo) (?:proporcionar|ofrecer|dar|brindar)\w* (?:\w+ ){0,3}(?:asesoramiento|consejo|asesoria|recomendacion|informacion|diagnostico)")
# Una pregunta que depende de la anterior: "¿y en niños?", "¿cuál es la dosis?".
_FOLLOW_UP = re.compile(r"^(?:y|e|pero|entonces|tambien|ademas|continua|sigue|explica\w*|por que)\b|\b(?:eso|esa|ese|esto|lo anterior|dicho|mismo)\b")
_PATIENT = re.compile(r"\b(?:paciente|anos|meses|me duele|tengo|mi (?:hij[oa]|bebe|mama|papa|espos[oa])|nin[oa] de|mujer de|hombre de|acude|consulta por)\b")
_CHILD = re.compile(r"\b(?:nin[oa]s?|bebes?|lactante|recien nacid[oa]|neonato|mi hij[oa])\b")
_PREGNANT = re.compile(r"\b(?:embarazad[oa]|gestante|gestacion|puerper\w*|semanas de embarazo)\b")


def previous_question(messages: list[dict[str, str]]) -> str:
    """La pregunta anterior, solo si la última depende de ella."""
    asked = [m["content"].strip() for m in messages if m["role"] == "user"]
    plain = normalize(asked[-1]).lstrip("¿¡ ")
    return asked[-2] if len(asked) > 1 and (len(ask._terms(asked[-1])) < 2 or _FOLLOW_UP.search(plain)) else ""


def search_text(messages: list[dict[str, str]]) -> str:
    """Lo que se busca en las fuentes: la última pregunta y, si depende de la anterior, también esa."""
    return f"{previous_question(messages)} {messages[-1]['content'].strip()}".strip()[:600]


def red_flags(text: str) -> list[dict[str, str]]:
    """Alertas de las reglas clínicas cuando el mensaje describe a un paciente, sin depender del modelo."""
    plain = normalize(text)
    if not _PATIENT.search(plain):
        return []
    case: dict[str, Any] = {"chief_complaint": text}
    age = re.search(r"\b(\d{1,3}) (anos|meses)\b", plain)
    if age:
        case["age"] = int(age[1]) if age[2] == "anos" else round(int(age[1]) / 12, 2)
    module = "medicina-interna"
    if _PREGNANT.search(plain):
        module, case["sex"] = "ginecologia_obstetricia", "F"
    elif _CHILD.search(plain) or case.get("age", 99) < 15:
        module = "pediatria"
    flags = reason(case, module).get("red_flags") or []
    return [{"label": f.get("label") or "", "action": f.get("immediate_action") or f.get("suggested_action") or f.get("reason") or ""} for f in flags[:4]]


def history(messages: list[dict[str, str]]) -> list[dict[str, str]]:
    """Turnos previos más recientes que caben en el contexto, empezando por uno del médico."""
    kept: list[dict[str, str]] = []
    used = 0
    for message in reversed(messages[:-1]):
        content = message["content"].replace(MARK, "").strip()
        if len(content) > MAX_TURN_CHARS:
            content = content[:MAX_TURN_CHARS] + "…"
        if used + len(content) > MAX_HISTORY_CHARS:
            break
        used += len(content)
        kept.insert(0, {"role": message["role"], "content": content})
    while kept and kept[0]["role"] != "user":
        kept.pop(0)
    return kept


def quotes(query: str, sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Texto de las fuentes que se muestra junto a la respuesta, sin pasar por el modelo.

    En preguntas de conducta va la sección de pasos completa: un modelo pequeño omite la aspirina en un
    infarto o la dextrosa en una hipoglucemia aunque las tenga delante.
    """
    plain = normalize(query)
    if _ACTION.search(plain):
        for source in sources:
            named = ask.coverage(query, f"{source['title']} {source['section']}")
            if _STEPS.search(normalize(source["section"])) and named >= MIN_QUOTE and len(source["text"]) <= MAX_STEPS_CHARS:
                return [{"n": source["n"], "text": source["text"]}]
    if not ask._LITERAL.search(plain) and not any(s["kind"] == "ficha" for s in sources[:1]):
        return []
    # Una cita que no comparte nada con la pregunta distrae en vez de comprobar.
    return [{"n": s["n"], "text": s["key"]} for s in sources if s["key"] and ask.coverage(query, s["key"]) >= MIN_QUOTE][:2]


def _excerpt(source: dict[str, Any]) -> str:
    """Parte de la fuente que se entrega al modelo; incluye siempre la frase más relacionada."""
    text, key = source["text"], source["key"]
    at = text.find(key) if key else -1
    if at < 0 or at + len(key) <= MAX_SOURCE_CHARS:
        return text[:MAX_SOURCE_CHARS]
    start = max(0, min(at - 200, len(text) - MAX_SOURCE_CHARS))
    return "…" + text[start : start + MAX_SOURCE_CHARS]


def build_messages(messages: list[dict[str, str]], sources: list[dict[str, Any]]) -> list[dict[str, str]]:
    question = messages[-1]["content"].strip()
    before = previous_question(messages)
    if before:  # Los modelos pequeños pierden el tema si la pregunta no lo nombra.
        question = f"{question}\n(Sigue hablando del mismo tema que su pregunta anterior: «{before[:300]}»)"
    if re.search(r"\b(?:que (?:hago|hacer|le doy|doy)|primero|urgen\w*|emergen\w*)\b", normalize(question)):
        question += "\nDa todos los pasos, en orden, con los medicamentos que correspondan."
    if sources:
        blocks = "\n\n".join(f"[{s['n']}] {s['title']} — {s['section']}\n{_excerpt(s)}" for s in sources)
        question = f"FUENTES:\n\n{blocks}\n\nPREGUNTA DEL MÉDICO: {question}"
    return [{"role": "system", "content": SYSTEM}, *history(messages), {"role": "user", "content": question}]


def mark_figures(answer: str, known_text: str) -> tuple[str, bool]:
    """Marca cada cifra con unidad que no está en las fuentes ni en lo que escribió el médico."""
    known = ask._quantities(known_text)
    # Mismo largo que el original para poder insertar las marcas en su lugar.
    plain = re.sub(r"\[\d+\]", lambda m: " " * len(m[0]), answer).replace("í", "i").replace("Í", "I")
    plain = "".join(c.lower() if len(c.lower()) == 1 else c for c in plain)
    ends = [m.end() for m in ask._QUANTITY.finditer(plain) if ask._quantities(m[0]) - known]
    for end in reversed(ends):
        answer = answer[:end] + MARK + answer[end:]
    return answer, bool(ends)


def _without_repeats(text: str) -> str:
    seen, kept = set(), []
    for line in text.splitlines():
        plain = re.sub(r"^[\W\d]+", "", normalize(line)).strip()
        if len(plain) >= 15:
            if plain in seen:
                continue
            seen.add(plain)
        kept.append(line)
    return "\n".join(kept).strip()


def reply(messages: list[dict[str, str]], module_ids: list[str], embedder: Embedder, llm: Any) -> Iterator[dict[str, Any]]:
    question = messages[-1]["content"].strip()
    flags = red_flags(question)
    if flags:
        yield {"event": "flags", "flags": flags}
    yield {"event": "status", "message": "Buscando apoyo en las fuentes instaladas…"}
    query = search_text(messages)
    sources = ask.public_sources(ask.retrieve(query, module_ids, embedder, limit=MAX_SOURCES))
    for source in sources:
        if not source["key"]:  # Sin embeddings no hay frase elegida por significado: se toma la de más términos en común.
            best = ask._sentences(source["text"], query)
            source["key"] = ask._whole(source["text"], best[0]) if best else ""
    yield {"event": "sources", "sources": sources, "literal": quotes(query, sources)}
    yield {"event": "status", "message": "La IA está pensando…"}
    parts: list[str] = []
    looping = False
    for token in llm.stream_chat(build_messages(messages, sources), temperature=0.2, max_tokens=MAX_TOKENS):
        parts.append(token)
        yield {"event": "token", "text": token}
        if "\n" in token and ask._is_looping("".join(parts).rpartition("\n")[0]):
            looping = True
            break
    text = "".join(parts).strip()
    warnings = []
    if looping or ask._is_looping(text):
        text = _without_repeats(text)
        warnings.append(CUT)
    elif len(parts) >= MAX_TOKENS - 2:
        warnings.append(LONG)
    written = "\n".join(m["content"] for m in messages if m["role"] == "user")
    text, unverified = mark_figures(text, written + "\n" + "\n".join(s["text"] for s in sources))
    if _REFUSAL.search(normalize(text)):
        warnings.append(REFUSED)
    if unverified:
        warnings.append(UNVERIFIED)
    if not sources:
        warnings.append(NO_SOURCES)
    yield {"event": "done", "answer": text, "warnings": warnings, "disclaimer": DISCLAIMER}
