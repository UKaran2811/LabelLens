"""
ingest_efsa.py  —  populate ChromaDB from the EFSA OpenFoodTox export
Run once locally, then commit ./chroma_db/ into your repo.

Usage:
    python ingest_efsa.py                   # ingest all 3175 substances
    python ingest_efsa.py --limit 500       # quick test run
"""
import json, argparse, chromadb
from sentence_transformers import SentenceTransformer

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--data", default="efsa_food_substances.json")
    parser.add_argument("--db", default="./chroma_db")
    args = parser.parse_args()

    with open(args.data, encoding="utf-8") as f:
        docs = json.load(f)
    if args.limit:
        docs = docs[:args.limit]

    print(f"Loading {len(docs)} substances...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    client = chromadb.PersistentClient(path=args.db)
    # Delete + recreate for a clean ingest
    try:
        client.delete_collection("additives")
    except Exception:
        pass
    col = client.get_or_create_collection(
        "additives",
        metadata={"hnsw:space": "cosine"}
    )

    BATCH = 64
    texts  = [d["rag_document"] for d in docs]
    ids    = [d["id"][:63] for d in docs]   # ChromaDB id limit
    metas  = [{
        "name":     d["name"],
        "category": d["category"],
        "cas":      d["cas"],
        "efsa_code":d["efsa_code"],
        "adi_lower":str(d["adi_lower"] or ""),
        "adi_unit": d["adi_unit"],
    } for d in docs]

    for i in range(0, len(texts), BATCH):
        batch_texts = texts[i:i+BATCH]
        embeddings  = model.encode(batch_texts, show_progress_bar=False).tolist()
        col.add(
            documents  = batch_texts,
            embeddings = embeddings,
            ids        = ids[i:i+BATCH],
            metadatas  = metas[i:i+BATCH],
        )
        print(f"  ingested {min(i+BATCH, len(texts))}/{len(texts)}")

    print(f"Done. Collection size: {col.count()}")

if __name__ == "__main__":
    main()
