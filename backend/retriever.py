from core import chroma_client
from embedder import encode

_col = None

def _get_collection():
    global _col
    if _col is None:
        _col = chroma_client.get_collection("additives")
    return _col


def query_additives(query: str, n_results: int = 5) -> list:
    col = _get_collection()
    embedding = encode([query])

    results = col.query(
        query_embeddings=embedding,
        n_results=n_results,
        include=["documents", "metadatas", "distances"]
    )

    hits = []
    for doc, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        hits.append({
            "document": doc,
            "name":     meta.get("name"),
            "category": meta.get("category"),
            "adi":      meta.get("adi_lower"),
            "adi_unit": meta.get("adi_unit"),
            "score":    round(1 - dist, 3),
        })
    return hits