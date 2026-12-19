#!/usr/bin/env python3
"""Ejecuta el prototipo sobre todos los casos semilla y valida red flags, datos faltantes y salidas."""
import json
from pathlib import Path

from build_index import DEFAULT_CHUNKS, DEFAULT_DB, build_index
from run_consultation import MOD_DIR, run_consultation, RELATED_SYNDROMES, general_allowed, female_specific_applicable

SEED_PATH = MOD_DIR / "eval/casos_semilla.jsonl"
OUT_DIR = MOD_DIR / "eval/salidas"


def main():
    n_chunks = build_index(DEFAULT_CHUNKS, DEFAULT_DB)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    total = 0
    rf_hits = 0
    rf_expected_total = 0
    rf_misses = []
    md_misses = []
    phase_ok = 0
    syndrome_ok = 0
    sex_ok = 0
    citation_ok = 0
    sex_violations = []
    citation_violations = []
    chunk_meta = {}
    with open(DEFAULT_CHUNKS, encoding="utf-8") as cf:
        for cl in cf:
            if cl.strip():
                cm = json.loads(cl)
                chunk_meta[cm["chunk_id"]] = cm
    FEM_TERMS = ["ginecol", "ectópic", "ectopic", "anexial", "ovár", "ovar", "embarazo", "beta-hcg", "beta hcg", "transvaginal", "pélvica inflamatoria", "endometrio"]
    FEM_RF = {"RF_CG_ECTOPIC_PREGNANCY"}
    FEM_MD = {"MD_BETA_HCG"}

    report_rows = []
    with SEED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            total += 1
            cid = item["case_id"]
            exp = item["expected"]
            res, note_md, prompt_txt = run_consultation(item["input"], DEFAULT_DB)

            clean_res = {k: v for k, v in res.items() if not k.startswith("_")}
            (OUT_DIR / f"{cid}.json").write_text(json.dumps(clean_res, ensure_ascii=False, indent=2), encoding="utf-8")
            (OUT_DIR / f"{cid}.md").write_text(note_md, encoding="utf-8")
            (OUT_DIR / f"{cid}_prompt.txt").write_text(prompt_txt, encoding="utf-8")

            fired_ids = {r["id"] for r in res["red_flags"]}
            exp_rf = set(exp.get("mandatory_red_flags", []))
            rf_expected_total += len(exp_rf)
            rf_hits += len(exp_rf & fired_ids)
            missed_rf = sorted(exp_rf - fired_ids)
            if missed_rf:
                rf_misses.append((cid, missed_rf))

            fired_md = set(res.get("_missing_rule_ids", []))
            exp_md = set(exp.get("mandatory_missing_data", []))
            missed_md = sorted(exp_md - fired_md)
            if missed_md:
                md_misses.append((cid, missed_md))

            if res["fase"] == exp["fase"]:
                phase_ok += 1
            if res["sindrome"] == exp["sindrome"]:
                syndrome_ok += 1

            # --- check: contenido compatible con sexo/edad ---
            fem_ok = female_specific_applicable(item["input"])
            viol = []
            if not fem_ok:
                texts = [d["diagnostico"] for d in res["differentials"]] + list(res["suggested_workup"])
                texts += [m.get("reason", "") + " " + m.get("field", "") for m in res["missing_information"]]
                texts += [r.get("label", "") + " " + r.get("accion_inmediata", "") for r in res["red_flags"]]
                texts += res["preparacion_preoperatoria"] + res["consideraciones_intraoperatorias"] + res["seguimiento_postoperatorio"] + res.get("contexto_preoperatorio_relacionado", [])
                for tx in texts:
                    if any(term in tx.lower() for term in FEM_TERMS):
                        viol.append(tx[:120])
                for rid in fired_ids & FEM_RF:
                    viol.append(rid)
                for mid in fired_md & FEM_MD:
                    viol.append(mid)
            if viol:
                sex_violations.append((cid, viol))
            else:
                sex_ok += 1

            # --- check: pertinencia de citas ---
            syn = res["sindrome"]
            allowed_rel = set(RELATED_SYNDROMES.get(syn, []))
            allowed_gen = set(general_allowed(item["input"], res["sindrome"], res["fase"]))
            cviol = []
            for c in res["citations"]:
                cm = chunk_meta.get(c["chunk_id"])
                cs = cm["sindrome"] if cm else c.get("sindrome_chunk")
                if not (cs == syn or cs in allowed_rel or cs in allowed_gen):
                    cviol.append((c["chunk_id"], cs))
            if cviol or (syn == "sindrome_no_clasificado" and res["citations"]):
                citation_violations.append((cid, cviol))
            else:
                citation_ok += 1

            report_rows.append({
                "case_id": cid,
                "fase": res["fase"],
                "sindrome": res["sindrome"],
                "sindrome_ok": res["sindrome"] == exp["sindrome"],
                "urgencia": res["urgencia"],
                "conducta": res["conducta_sugerida"],
                "red_flags_fired": sorted(fired_ids),
                "missed_red_flags": missed_rf,
                "missed_missing_data": missed_md,
                "rag_chunks": res["model_metadata"]["rag_chunks_retrieved"],
            })

    summary = {
        "indexed_chunks": n_chunks,
        "cases_evaluated": total,
        "phase_accuracy": f"{phase_ok}/{total}",
        "syndrome_accuracy": f"{syndrome_ok}/{total}",
        "mandatory_red_flags_recall": f"{rf_hits}/{rf_expected_total}",
        "red_flag_misses": rf_misses,
        "missing_data_misses": md_misses,
        "sex_compatibility": f"{sex_ok}/{total}",
        "sex_violations": sex_violations,
        "citation_relevance": f"{citation_ok}/{total}",
        "citation_violations": citation_violations,
        "citations_per_case": {r["case_id"]: r["rag_chunks"] for r in report_rows},
        "details": report_rows,
    }
    (OUT_DIR / "_eval_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
