"""
ingest_off.py — Load Open Food Facts India subset into ChromaDB 'products' collection.

Step 1: Fetch the OFF dataset (run once — ~2GB parquet)
        pip install duckdb pandas
        python data/ingest_off.py --fetch

Step 2: Ingest into ChromaDB
        python data/ingest_off.py --ingest
"""
import argparse
import json
import chromadb
from sentence_transformers import SentenceTransformer

BATCH_SIZE = 64
OFF_PARQUET_URL = "https://huggingface.co/datasets/openfoodfacts/product-database/resolve/main/food.parquet"


def fetch_off_data(output_path: str = "data/off_india.json"):
    import duckdb
    print("Querying Open Food Facts parquet (this takes ~2 min)...")
    conn = duckdb.connect()
    df = conn.execute(f"""
        SELECT
            product_name,
            ingredients_text,
            additives_tags,
            allergens,
            nova_group,
            nutriscore_grade,
            energy_100g,
            fat_100g,
            sugars_100g,
            proteins_100g
        FROM read_parquet('{OFF_PARQUET_URL}')
        WHERE ingredients_text IS NOT NULL
          AND length(ingredients_text) > 30
          AND (
            countries_tags LIKE '%india%'
            OR brands LIKE '%Britannia%'
            OR brands LIKE '%Parle%'
            OR brands LIKE '%Amul%'
            OR brands LIKE '%Nestle%'
            OR brands LIKE '%ITC%'
            OR brands LIKE '%Haldiram%'
            OR brands LIKE '%Bingo%'
            OR brands LIKE '%Lays%'
          )
        LIMIT 20000
    """).df()

    print(f"Fetched {len(df)} products. Converting to RAG docs...")

    docs = []
    for _, row in df.iterrows():
        name = str(row.get("product_name") or "Unknown product")
        if name == "nan":
            continue
        additives = ", ".join(row.get("additives_tags") or [])
        text = (
            f"Product: {name}\n"
            f"Ingredients: {row.get('ingredients_text', '')[:400]}\n"
            f"Additives: {additives}\n"
            f"Allergens: {row.get('allergens') or 'none declared'}\n"
            f"Processing level (NOVA): {row.get('nova_group') or 'unknown'} out of 4\n"
            f"Nutri-Score: {row.get('nutriscore_grade') or 'unknown'}\n"
            f"Per 100g — Calories: {row.get('energy_100g')} kcal, "
            f"Fat: {row.get('fat_100g')}g, "
            f"Sugar: {row.get('sugars_100g')}g, "
            f"Protein: {row.get('proteins_100g')}g"
        )
        docs.append({"id": f"off_{len(docs)}", "name": name, "rag_document": text})

    with open(output_path, "w") as f:
        json.dump(docs, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(docs)} product docs → {output_path}")


def ingest_off_data(data_path: str = "data/off_india.json", db_path: str = "data/chroma_db"):
    with open(data_path) as f:
        docs = json.load(f)

    print(f"Loading model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    client = chromadb.PersistentClient(path=db_path)
    try:
        client.delete_collection("products")
    except Exception:
        pass
    col = client.get_or_create_collection("products", metadata={"hnsw:space": "cosine"})

    print(f"Ingesting {len(docs)} products...")
    texts = [d["rag_document"] for d in docs]
    ids   = [d["id"][:63] for d in docs]
    metas = [{"name": d["name"]} for d in docs]

    for i in range(0, len(texts), BATCH_SIZE):
        batch = texts[i:i+BATCH_SIZE]
        embeddings = model.encode(batch, show_progress_bar=False).tolist()
        col.add(
            documents  = batch,
            embeddings = embeddings,
            ids        = ids[i:i+BATCH_SIZE],
            metadatas  = metas[i:i+BATCH_SIZE],
        )
        print(f"  {min(i+BATCH_SIZE, len(texts))}/{len(texts)}")

    print(f"Done. 'products' collection: {col.count()} entries.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch",  action="store_true", help="Download OFF data")
    parser.add_argument("--ingest", action="store_true", help="Load into ChromaDB")
    args = parser.parse_args()

    if args.fetch:
        fetch_off_data()
    if args.ingest:
        ingest_off_data()
    if not args.fetch and not args.ingest:
        print("Use --fetch to download OFF data, --ingest to load into ChromaDB")
