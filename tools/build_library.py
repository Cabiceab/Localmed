#!/usr/bin/env python3
"""Construye la biblioteca general para "Pregúntele a Localmed".

Solo usa fuentes que permiten redistribución comercial:
- MedlinePlus en español (resúmenes de temas de salud, dominio público, NLM).
- openFDA (fichas técnicas de medicamentos, CC0).
- Europe PMC: guías con licencia CC BY verificada en el XML de cada artículo.

También incluye los motivos del catálogo clínico propio que no tienen documento. Si el catálogo
cambia, hay que volver a ejecutarlo.

Uso: python tools/build_library.py [--cache carpeta]
Escribe chunks.jsonl, sources.json y vectors_e5.npz en knowledge-base/sources/biblioteca. Necesita internet;
el programa instalado no.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import time
import unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import httpx
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "knowledge-base" / "sources" / "biblioteca"
CHUNK_CHARS = 1400
MAX_GUIDES = 260
MAX_GUIDE_CHUNKS = 9

# español=nombre en la ficha de la FDA
DRUGS = """
acetaminofén=acetaminophen;ácido acetilsalicílico=aspirin;ácido fólico=folic acid;ácido tranexámico=tranexamic acid;
ácido valproico=valproic acid;aciclovir=acyclovir;adenosina=adenosine;albendazol=albendazole;alopurinol=allopurinol;
alprazolam=alprazolam;alteplasa=alteplase;amikacina=amikacin sulfate;amiodarona=amiodarone hydrochloride;
amitriptilina=amitriptyline hydrochloride;amlodipino=amlodipine besylate;amoxicilina=amoxicillin;
amoxicilina clavulanato=amoxicillin and clavulanate potassium;ampicilina=ampicillin sodium;
ampicilina sulbactam=ampicillin and sulbactam;anfotericina B=amphotericin b;apixabán=apixaban;aripiprazol=aripiprazole;
atenolol=atenolol;atorvastatina=atorvastatin calcium;atropina=atropine sulfate;azitromicina=azithromycin;
baclofeno=baclofen;beclometasona=beclomethasone dipropionate;betametasona=betamethasone;bisoprolol=bisoprolol fumarate;
budesonida=budesonide;bupropión=bupropion hydrochloride;captopril=captopril;carbamazepina=carbamazepine;
carvedilol=carvedilol;cefalexina=cephalexin;cefazolina=cefazolin sodium;cefepima=cefepime hydrochloride;
cefotaxima=cefotaxime;ceftazidima=ceftazidime;ceftriaxona=ceftriaxone sodium;cefuroxima=cefuroxime axetil;
celecoxib=celecoxib;cetirizina=cetirizine hydrochloride;ciprofloxacina=ciprofloxacin;citalopram=citalopram;
claritromicina=clarithromycin;clindamicina=clindamycin hydrochloride;clonazepam=clonazepam;clonidina=clonidine hydrochloride;
clopidogrel=clopidogrel bisulfate;clozapina=clozapine;colchicina=colchicine;dabigatrán=dabigatran etexilate mesylate;
dapagliflozina=dapagliflozin;dexametasona=dexamethasone;dexmedetomidina=dexmedetomidine hydrochloride;diazepam=diazepam;
diclofenaco=diclofenac sodium;digoxina=digoxin;diltiazem=diltiazem hydrochloride;difenhidramina=diphenhydramine hydrochloride;
dobutamina=dobutamine hydrochloride;dopamina=dopamine hydrochloride;doxiciclina=doxycycline hyclate;duloxetina=duloxetine hydrochloride;
empagliflozina=empagliflozin;enalapril=enalapril maleate;enoxaparina=enoxaparin sodium;epinefrina adrenalina=epinephrine;
eritromicina=erythromycin;escitalopram=escitalopram oxalate;esomeprazol=esomeprazole magnesium;espironolactona=spironolactone;
etambutol=ethambutol hydrochloride;fenitoína=phenytoin sodium;fenobarbital=phenobarbital;fentanilo=fentanyl citrate;
finasterida=finasteride;fluconazol=fluconazole;flumazenil=flumazenil;fluoxetina=fluoxetine hydrochloride;
furosemida=furosemide;gabapentina=gabapentin;gentamicina=gentamicin sulfate;glibenclamida gliburida=glyburide;
glimepirida=glimepiride;glucagón=glucagon;haloperidol=haloperidol;heparina=heparin sodium;hidralazina=hydralazine hydrochloride;
hidroclorotiazida=hydrochlorothiazide;hidrocortisona=hydrocortisone sodium succinate;hidroxicloroquina=hydroxychloroquine sulfate;
ibuprofeno=ibuprofen;insulina glargina=insulin glargine;insulina lispro=insulin lispro;insulina humana regular=insulin human;
ipratropio=ipratropium bromide;isoniazida=isoniazid;isosorbida=isosorbide dinitrate;ivermectina=ivermectin;
ketamina=ketamine hydrochloride;ketorolaco=ketorolac tromethamine;labetalol=labetalol hydrochloride;lactulosa=lactulose;
lamotrigina=lamotrigine;levetiracetam=levetiracetam;levofloxacina=levofloxacin;levotiroxina=levothyroxine sodium;
lidocaína=lidocaine hydrochloride;linezolid=linezolid;litio=lithium carbonate;loperamida=loperamide hydrochloride;
loratadina=loratadine;lorazepam=lorazepam;losartán=losartan potassium;sulfato de magnesio=magnesium sulfate;manitol=mannitol;
medroxiprogesterona=medroxyprogesterone acetate;meropenem=meropenem;metformina=metformin hydrochloride;metimazol=methimazole;
metotrexato=methotrexate;metildopa=methyldopa;metilergonovina=methylergonovine maleate;metilprednisolona=methylprednisolone;
metoclopramida=metoclopramide;metoprolol=metoprolol tartrate;metronidazol=metronidazole;midazolam=midazolam;
misoprostol=misoprostol;montelukast=montelukast sodium;morfina=morphine sulfate;naloxona=naloxone hydrochloride;
naproxeno=naproxen;neostigmina=neostigmine methylsulfate;nifedipino=nifedipine;nitrofurantoína=nitrofurantoin;
nitroglicerina=nitroglycerin;norepinefrina=norepinephrine bitartrate;nistatina=nystatin;olanzapina=olanzapine;
omeprazol=omeprazole;ondansetrón=ondansetron;oseltamivir=oseltamivir phosphate;oxacilina=oxacillin;oxitocina=oxytocin;
oxicodona=oxycodone hydrochloride;pantoprazol=pantoprazole sodium;penicilina G benzatínica=penicillin g benzathine;
penicilina G=penicillin g potassium;permetrina=permethrin;piperacilina tazobactam=piperacillin and tazobactam;
pirazinamida=pyrazinamide;prednisolona=prednisolone;prednisona=prednisone;pregabalina=pregabalin;
propiltiouracilo=propylthiouracil;propofol=propofol;propranolol=propranolol hydrochloride;quetiapina=quetiapine fumarate;
rifampicina=rifampin;risperidona=risperidone;rivaroxabán=rivaroxaban;rocuronio=rocuronium bromide;rosuvastatina=rosuvastatin calcium;
sacubitrilo valsartán=sacubitril and valsartan;salbutamol albuterol=albuterol sulfate;salmeterol fluticasona=fluticasone propionate and salmeterol;
semaglutida=semaglutide;sertralina=sertraline hydrochloride;sildenafilo=sildenafil;simvastatina=simvastatin;sitagliptina=sitagliptin;
succinilcolina=succinylcholine chloride;sulfasalazina=sulfasalazine;sumatriptán=sumatriptan;tamoxifeno=tamoxifen citrate;
tamsulosina=tamsulosin hydrochloride;terbinafina=terbinafine;tiotropio=tiotropium bromide;topiramato=topiramate;
tramadol=tramadol hydrochloride;trimetoprim sulfametoxazol=sulfamethoxazole and trimethoprim;valaciclovir=valacyclovir hydrochloride;
valsartán=valsartan;vancomicina=vancomycin hydrochloride;vasopresina=vasopressin;venlafaxina=venlafaxine hydrochloride;
verapamilo=verapamil hydrochloride;warfarina=warfarin sodium;ácido zoledrónico=zoledronic acid;zolpidem=zolpidem tartrate
"""
# sección de la ficha -> (título en español, máximo de fragmentos)
LABEL_SECTIONS = {
    "boxed_warning": ("Advertencia de recuadro", 1),
    "indications_and_usage": ("Indicaciones", 2),
    "dosage_and_administration": ("Dosis y administración", 5),
    "contraindications": ("Contraindicaciones", 1),
    "drug_interactions": ("Interacciones", 2),
    "pregnancy": ("Embarazo", 1),
    "warnings": ("Advertencias", 2),
}
# Artículos CC BY elegidos a mano para vacíos detectados con tools/eval_ask.py.
CURATED = ("PMC10435429", "PMC9413886",  # dipirona: agranulocitosis y exposición en el embarazo
           "PMC6787133", "PMC10856115", "PMC11570618",  # asma: crisis en adultos
           "PMC13151662", "PMC13233391")  # ACV isquémico agudo
NOT_CLINICAL = re.compile(
    r"report(?:ing)? (?:guideline|item|standard|recommendation)|PRISMA|CONSORT|STROBE|SPIRIT|TRIPOD|checklist|animal|veterinar|canine|feline|"
    r"mice|equine|systematic review protocol|study protocol|bioinformatic|nomenclature|autophagy|flow cytometry|good publication|"
    r"for research|cancer research|preclinical|qualitative|intervention development|core outcome|extracellular vesic|epithelial-mesench|"
    r"psychophysiolog|carcinogen safety|radiomics|patholog(?:y|ical) (?:workflow|definitions|society)|spatial profil|transcriptom|medical physics|"
    r"quality indicators|training in|artificial intelligence|endodontic|EMQN|stimulus test|covid|sars-cov|ncov|"
    r"meta-analys|guideline development|retraction|erratum|correction to", re.I)
GOOD_SECTION = re.compile(r"recommend|treatment|management|diagnos|therap|summary|key |dose|dosing|prevention|screening|monitor", re.I)
BAD_SECTION = re.compile(r"method|search|reference|funding|conflict|author|acknowledg|abbrevia|appendix|research|limitation|supplement", re.I)


def clean(text: str) -> str:
    text = re.sub(r"<li>", " • ", text or "")
    text = re.sub(r"</(?:p|li|ul|h\d)>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"[ \t\xa0]+", " ", text)
    return re.sub(r"\s*\n\s*", "\n", text).strip()


def split(text: str, limit: int = CHUNK_CHARS) -> list[str]:
    """Corta en fin de frase. Nunca descarta una frase dentro de un fragmento."""
    pieces, current = [], ""
    for sentence in re.split(r"(?<=[.;:])\s+(?=[A-ZÁÉÍÓÚ¿•\d(])|\n", text):
        while len(sentence) > limit * 2:
            cut = sentence.rfind(" ", 0, limit) + 1 or limit
            pieces.append((current + " " + sentence[:cut]).strip())
            current, sentence = "", sentence[cut:]
        if current and len(current) + len(sentence) > limit:
            pieces.append(current)
            current = ""
        current = (current + " " + sentence).strip()
    return [*pieces, current] if current else pieces


def slug(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


class Fetcher:
    def __init__(self, cache: Path) -> None:
        self.cache = cache
        cache.mkdir(parents=True, exist_ok=True)
        self.client = httpx.Client(timeout=90, follow_redirects=True, headers={"User-Agent": "kb-builder/1.0"})

    def get(self, key: str, url: str, params: dict | None = None) -> str:
        path = self.cache / slug(key)
        if path.is_file():
            return path.read_text(encoding="utf-8")
        for attempt in range(2):
            try:
                response = self.client.get(url, params=params)
                if response.status_code == 404:
                    text = ""
                    break
                response.raise_for_status()
                text = response.content.decode("utf-8", "replace")
                break
            except httpx.HTTPError:
                if attempt == 1:
                    print("Omitido por error del servidor:", key)
                    return ""
                time.sleep(attempt + 1)
        path.write_text(text, encoding="utf-8")
        return text


def chunk(source_id: str, n: int, title: str, section: str, text: str, url: str, kind: str, year: str) -> dict:
    return {"chunk_id": f"{source_id}__c{n:02d}", "source_id": source_id, "fuente": title, "seccion": section,
            "text": text, "url": url, "tipo": kind, "anio": year}


def medlineplus(fetch: Fetcher) -> tuple[list[dict], list[dict]]:
    page = fetch.get("mp-index", "https://medlineplus.gov/xml.html")
    url = re.search(r"https://medlineplus\.gov/xml/mplus_topics_(\d{4})-\d\d-\d\d\.xml", page)
    root = ET.fromstring(fetch.get("mp-topics", url.group(0)))
    chunks, sources = [], []
    for topic in root.iter("health-topic"):
        if topic.get("language") != "Spanish":
            continue
        title, link = topic.get("title"), topic.get("url")
        # Los párrafos finales repiten la agencia de origen; no aportan contenido clínico.
        body = clean(topic.findtext("full-summary") or "")
        if len(body) < 200:
            continue
        also = ", ".join(clean(x.text or "") for x in topic.findall("also-called"))
        source_id = "mplus-" + str(topic.get("id"))
        for n, piece in enumerate(split(body), 1):
            text = f"{title}{f' ({also})' if also and n == 1 else ''}. {piece}"
            chunks.append(chunk(source_id, n, f"MedlinePlus: {title}", "Resumen", text, link, "educativo", url.group(1)))
        sources.append({"source_id": source_id, "title": title, "organization_or_journal": "MedlinePlus, National Library of Medicine",
                        "url": link, "license": "Dominio público (EE. UU.)", "redistributable": True})
    return chunks, sources


def openfda(fetch: Fetcher) -> tuple[list[dict], list[dict]]:
    pairs = [tuple(x.strip() for x in item.split("=")) for item in DRUGS.replace("\n", "").split(";") if "=" in item]

    def label(pair: tuple[str, str]) -> dict | None:
        spanish, english = pair
        for query in (f'openfda.generic_name.exact:"{english.upper()}"', f'openfda.generic_name:"{english}"',
                      f'openfda.substance_name:"{english.split()[0]}"'):
            raw = fetch.get("fda-" + english + "-" + query.split(":")[0], "https://api.fda.gov/drug/label.json",
                            {"search": query, "limit": 20})
            results = json.loads(raw).get("results", []) if raw else []
            full = [r for r in results if r.get("dosage_and_administration")]
            if full:
                # Fichas de prescripción (con interacciones y embarazo) antes que las de venta libre.
                best = max(full, key=lambda r: (sum(k in r for k in LABEL_SECTIONS), r.get("effective_time", "")))
                return {"es": spanish, "en": english, "label": best}
        return None

    chunks, sources, missing = [], [], []
    with ThreadPoolExecutor(3) as pool:
        for pair, found in zip(pairs, pool.map(label, pairs)):
            if not found:
                missing.append(pair[1])
                continue
            record, name = found["label"], found["es"]
            title = f"{name[0].upper()}{name[1:]} ({found['en']}) · ficha técnica FDA"
            route = ", ".join(record.get("openfda", {}).get("route", [])).lower()
            # "Tome 2 tabletas" no dice nada sin la concentración (fichas de venta libre).
            strength = clean(" ".join(record.get("active_ingredient") or []))[:160]
            url = "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=" + record.get("set_id", "")
            year = record.get("effective_time", "")[:4]
            source_id, n = "fda-" + slug(found["en"]), 0
            for key, (section, limit) in LABEL_SECTIONS.items():
                pieces = split(clean("\n".join(record.get(key) or [])))
                for index, piece in enumerate(pieces[:limit]):
                    n += 1
                    cut = " [La ficha continúa; consulte el enlace.]" if index == limit - 1 and len(pieces) > limit else ""
                    dose = f" Concentración de esta presentación: {strength}." if strength and key == "dosage_and_administration" else ""
                    text = f"{name} ({found['en']}{', vía ' + route if route else ''}). {section}:{dose} {piece}{cut}"
                    chunks.append(chunk(source_id, n, title, section, text, url, "ficha", year))
            sources.append({"source_id": source_id, "title": title, "organization_or_journal": "openFDA / DailyMed",
                            "year": year, "url": url, "license": "CC0 1.0 (openFDA)", "redistributable": True})
    print("Sin ficha:", missing)
    return chunks, sources


def section_text(node: ET.Element) -> str:
    parts = []
    for child in node:
        if child.tag in {"p", "list"}:
            parts.append(" ".join("".join(child.itertext()).split()))
        elif child.tag == "boxed-text":
            parts.append(" ".join(" ".join(child.itertext()).split()))
    return "\n".join(parts)


def guidelines(fetch: Fetcher) -> tuple[list[dict], list[dict]]:
    query = ('(PUB_TYPE:"practice guideline" OR PUB_TYPE:"guideline") AND LICENSE:"CC BY" AND OPEN_ACCESS:y '
             "AND FIRST_PDATE:[2019-01-01 TO 2026-12-31]")
    records, cursor = [], "*"
    for page in range(8):
        data = json.loads(fetch.get(f"epmc-list-{page}", "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                                    {"query": query, "format": "json", "pageSize": 200, "cursorMark": cursor, "sort": "CITED desc"}))
        rows = data["resultList"]["result"]
        records += rows
        if not rows or data.get("nextCursorMark") in (None, cursor):
            break
        cursor = data["nextCursorMark"]
    records = [r for r in records if r.get("pmcid") and not NOT_CLINICAL.search(r["title"])]
    # Más citadas por año: favorece lo vigente sobre lo antiguo.
    this_year = date.today().year
    records.sort(key=lambda r: r.get("citedByCount", 0) / (this_year - int(r["pubYear"]) + 1), reverse=True)
    records = records[: MAX_GUIDES * 2]
    extra = json.loads(fetch.get("epmc-curated-1", "https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                                 {"query": " OR ".join(f"PMCID:{i}" for i in CURATED), "format": "json", "pageSize": 50}))["resultList"]["result"]
    records = extra + [r for r in records if r["pmcid"] not in CURATED]

    def parse(record: dict) -> tuple[list[dict], dict] | None:
        raw = fetch.get("epmc-" + record["pmcid"], f"https://www.ebi.ac.uk/europepmc/webservices/rest/{record['pmcid']}/fullTextXML")
        if not raw:
            return None
        root = ET.fromstring(raw)
        permissions = root.find(".//permissions")
        license_xml = ET.tostring(permissions, encoding="unicode") if permissions is not None else ""
        if not re.search(r"creativecommons\.org/licenses/by/\d", license_xml) or re.search(r"licenses/by-(?:nc|nd|sa)", license_xml):
            return None
        title = " ".join(clean(record["title"]).split()).rstrip(".")
        url = f"https://pmc.ncbi.nlm.nih.gov/articles/{record['pmcid']}/"
        picked = [("Resumen", " ".join(" ".join(a.itertext()).split())) for a in root.findall(".//article-meta/abstract")[:1]]
        for sec in root.findall(".//body//sec"):
            name = " ".join("".join(sec.find("title").itertext()).split()) if sec.find("title") is not None else ""
            if GOOD_SECTION.search(name) and not BAD_SECTION.search(name):
                text = section_text(sec)
                if len(text) > 250:
                    picked.append((name[:120], text))
        source_id, chunks = "epmc-" + record["pmcid"].lower(), []
        for name, text in picked:
            for piece in split(text)[:3]:
                if len(chunks) < MAX_GUIDE_CHUNKS and len(piece) > 150:
                    chunks.append(chunk(source_id, len(chunks) + 1, title, name, f"{title}. {name}: {piece}", url, "guia", record["pubYear"]))
        if len(chunks) < 2:
            return None
        return chunks, {"source_id": source_id, "title": title, "authors": record.get("authorString"), "doi": record.get("doi"),
                        "organization_or_journal": record.get("journalTitle"), "year": record["pubYear"], "url": url,
                        "license": "CC BY", "license_url": re.search(r"https?://creativecommons\.org/licenses/by/[\d.]+", license_xml).group(0),
                        "redistributable": True}

    chunks, sources = [], []
    with ThreadPoolExecutor(8) as pool:
        for parsed in pool.map(parse, records):
            if parsed and len(sources) < MAX_GUIDES + len(CURATED):
                chunks += parsed[0]
                sources.append(parsed[1])
    return chunks, sources


def catalog() -> tuple[list[dict], list[dict]]:
    """Motivos del catálogo clínico del proyecto que no tienen documento propio en el buscador."""
    sys.path.insert(0, str(ROOT / "src" / "core"))
    from localmed.clinical_reasoner import load_catalog

    documented = {path.stem for path in (ROOT / "knowledge-base" / "sources").rglob("motivos-consulta/*.md")}
    labels = {"now": "Qué hacer ahora", "workup_basic": "Estudios básicos", "workup_advanced": "Estudios avanzados", "workup_lab": "Laboratorio", "workup_imaging": "Imágenes", "refer": "Cuándo remitir"}
    chunks, sources = [], []
    for item in load_catalog()["complaints"]:
        if item["id"] in documented or item.get("modules") == ["radiologia"]:
            continue
        documented.add(item["id"])
        title, source_id = f"{item['label']}: abordaje por motivo de consulta", "catalogo-" + slug(item["id"])
        diffs = [f"• {d['name']}{' (no omitir)' if d.get('kind') == 'cant_miss' else ''}. {d.get('reasoning') or ''} "
                 f"{'Estudio sugerido: ' + d['suggested_test'] if d.get('suggested_test') else ''}".strip() for d in item.get("differentials") or []]
        flags = [f"• {f.get('label')}: {f.get('reason') or ''} {f.get('action') or ''}".strip() for f in item.get("red_flags") or []]
        plan = [f"{labels.get(key, key.replace('_', ' '))}: " + " ".join(values) for key, values in (item.get("management") or {}).items() if values]
        n = 0
        for section, lines in (("Diagnósticos diferenciales", diffs), ("Banderas rojas", flags), ("Manejo y remisión", plan)):
            for piece in split("\n".join(lines)) if lines else []:
                n += 1
                chunks.append(chunk(source_id, n, title, section, f"{item['label']}. {section}: {piece}", "", "catalogo", ""))
        sources.append({"source_id": source_id, "title": title, "organization_or_journal": "Localmed, borrador pendiente de revisión médica",
                        "url": "", "license": "Contenido original del proyecto", "redistributable": True})
    return chunks, sources


def write_vectors() -> None:
    """Calcula los vectores en lotes de longitud parecida, que evitan procesar relleno. Reutiliza los ya hechos."""
    sys.path.insert(0, str(ROOT / "src" / "core"))
    from localmed.embeddings import Embedder

    embedder, path = Embedder(), OUT / "vectors_e5.npz"
    if not embedder.semantic:
        path.unlink(missing_ok=True)
        print("Sin embeddings ONNX: cada equipo calculará los vectores en su primer arranque.")
        return
    raw = (OUT / "chunks.jsonl").read_bytes()
    texts = [json.loads(line)["text"] for line in raw.decode("utf-8").split("\n") if line]
    keys = np.array([hashlib.sha256(text.encode()).hexdigest()[:20] for text in texts])
    known: dict[str, np.ndarray] = {}
    if path.is_file():
        with np.load(path, allow_pickle=False) as old:
            known = dict(zip(old["keys"].tolist(), old["vectors"].astype(np.float32)))
    ids = [embedder._tokenize("passage: " + text)[:512] for text in texts]
    names = {item.name for item in embedder.session.get_inputs()}
    vectors = np.zeros((len(ids), 384), dtype=np.float32)
    for i, key in enumerate(keys.tolist()):
        if key in known:
            vectors[i] = known[key]
    order = sorted((i for i, key in enumerate(keys.tolist()) if key not in known), key=lambda i: len(ids[i]))
    for start in range(0, len(order), 16):
        batch = order[start : start + 16]
        width = max(len(ids[i]) for i in batch)
        tokens = np.array([ids[i] + [1] * (width - len(ids[i])) for i in batch], dtype=np.int64)
        mask = np.array([[1] * len(ids[i]) + [0] * (width - len(ids[i])) for i in batch], dtype=np.int64)
        feeds = {"input_ids": tokens, "attention_mask": mask, "token_type_ids": np.zeros_like(tokens)}
        output = embedder.session.run(None, {k: v for k, v in feeds.items() if k in names})[0]
        pooled = (output * mask[..., None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
        vectors[batch] = pooled / np.linalg.norm(pooled, axis=1, keepdims=True)
        if start % 800 == 0:
            print(f"vectores {start}/{len(order)}", flush=True)
    np.savez_compressed(path, vectors=vectors.astype(np.float16), keys=keys, sha256=hashlib.sha256(raw).hexdigest())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", default=str(ROOT / "data" / "library-cache"))
    parser.add_argument("--step", choices=["all", "chunks", "vectors"], default="all")
    args = parser.parse_args()
    if args.step == "vectors":
        write_vectors()
        return
    fetch = Fetcher(Path(args.cache))
    names = ("MedlinePlus", "openFDA", "Guías CC BY", "Catálogo propio")
    with ThreadPoolExecutor(3) as pool:
        parts = [job.result() for job in [pool.submit(fn, fetch) for fn in (medlineplus, openfda, guidelines)]]
    parts.append(catalog())
    chunks = [c for part in parts for c in part[0]]
    sources = [s for part in parts for s in part[1]]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "chunks.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in chunks), encoding="utf-8", newline="\n")
    (OUT / "sources.json").write_text(json.dumps({
        "module": "biblioteca", "generated_date": date.today().isoformat(),
        "license_policy": "Solo dominio público, CC0 o CC BY verificada en el XML del artículo. CC BY exige atribución.",
        "sources": sources}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for name, part in zip(names, parts):
        print(f"{name}: {len(part[1])} fuentes, {len(part[0])} fragmentos", flush=True)
    if args.step == "all":
        write_vectors()


if __name__ == "__main__":
    main()
