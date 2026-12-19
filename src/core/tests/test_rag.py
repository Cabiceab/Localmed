from localmed.rag import build_index, search


def test_rag_retrieves_chest_pain_source():
    build_index("medicina-interna")
    hits = search("medicina-interna", "dolor torácico opresivo síndrome coronario ECG", limit=5)
    assert hits
    blob = " ".join(hit["title"] + " " + hit["text"] for hit in hits).lower()
    assert "torác" in blob or "torac" in blob or "coronario" in blob
    assert all(hit["chunk_id"] and hit["title"] for hit in hits)


def test_rag_cirugia_obstruccion():
    build_index("cirugia-general")
    hits = search("cirugia-general", "obstrucción intestinal adherencias bridas", limit=5)
    assert hits
    blob = " ".join(hit["text"] for hit in hits).lower()
    assert "obstruc" in blob or "adheren" in blob or "brida" in blob
