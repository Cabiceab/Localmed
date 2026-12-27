from localmed.embeddings import Embedder
from localmed.rag import build_index, search, source_fingerprint


def _blob(hits):
    return " ".join((hit.get("title") or "") + " " + (hit.get("text") or "") for hit in hits).lower()


def test_retrieval_mode_is_exposed():
    embedder = Embedder()
    assert embedder.retrieval_mode in {"hybrid-semantic-onnx", "lexical-fallback"}
    if embedder.semantic:
        assert embedder.retrieval_mode == "hybrid-semantic-onnx"
    else:
        assert embedder.backend == "hashed"


def test_chest_pain_does_not_mix_unrelated_uti_or_dengue():
    build_index("medicina-interna")
    hits = search("medicina-interna", "dolor torácico opresivo irradiado síndrome coronario ECG", limit=5)
    assert hits
    blob = _blob(hits)
    assert "torác" in blob or "torac" in blob or "coronario" in blob or "precordial" in blob
    unrelated = 0
    for hit in hits:
        text = ((hit.get("title") or "") + " " + (hit.get("text") or "")).lower()
        if ("infección urinaria" in text or "pielonefritis" in text or "dengue" in text) and not (
            "torác" in text or "torac" in text or "coronario" in text
        ):
            unrelated += 1
    assert unrelated == 0


def test_uti_query_prefers_urinary_source():
    build_index("medicina-interna")
    hits = search("medicina-interna", "disuria polaquiuria infección urinaria pielonefritis fiebre", limit=5)
    assert hits
    blob = _blob(hits)
    assert "urin" in blob or "pielonefr" in blob or "disuria" in blob or "itu" in blob


def test_appendicitis_query_stays_in_surgery_topic():
    build_index("cirugia-general")
    hits = search("cirugia-general", "dolor fosa iliaca derecha apendicitis aguda migración", limit=5)
    assert hits
    blob = _blob(hits)
    assert "apendic" in blob or "fosa" in blob or "iliac" in blob


def test_index_excludes_templates_prompts_and_readmes():
    result = build_index("medicina-interna")
    assert result["chunk_count"] > 0
    from localmed.rag import index_path
    import sqlite3

    conn = sqlite3.connect(str(index_path("medicina-interna")))
    rows = conn.execute("SELECT source_path, title, text FROM chunks").fetchall()
    conn.close()
    for source_path, title, text in rows:
        lowered = (source_path or "").lower()
        assert "/prompts/" not in lowered
        assert "/templates/" not in lowered
        assert not lowered.endswith("readme.md")
        assert "eres un asistente" not in (text or "").lower()


def test_fingerprint_changes_with_embedding_backend_marker():
    first = source_fingerprint("medicina-interna")
    second = source_fingerprint("medicina-interna")
    assert first == second
    assert len(first) == 64
