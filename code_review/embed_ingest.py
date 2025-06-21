# === FILE: code_review/embed_ingest.py ===

import argparse
import json
from pathlib import Path
import shutil

import chromadb
from sentence_transformers import SentenceTransformer

from code_review.config import cfg, logger  # Update import path as needed

COLLECTION_NAME = 'code_review_reports'


def get_embedding_model():
    model_name = getattr(cfg, 'embedding_model_name', 'all-MiniLM-L6-v2')
    return SentenceTransformer(model_name)


def ingest_reports(json_paths):
    print("Starting ingestion!")
    chroma = chromadb.PersistentClient(path=str(cfg.cache_dir / "chroma_db"))
    if COLLECTION_NAME in [col.name for col in chroma.list_collections()]:
        collection = chroma.get_collection(COLLECTION_NAME)
        print(f"Using existing collection: {COLLECTION_NAME}")
    else:
        collection = chroma.create_collection(name=COLLECTION_NAME)
        print(f"Created new collection: {COLLECTION_NAME}")

    embedding_model = get_embedding_model()

    for path in json_paths:
        print(f"Loading {path}")
        with open(path, encoding='utf-8') as f:
            data = json.load(f)

        if not isinstance(data, list):
            print(f"ERROR: Data in {path} is not a list! Got {type(data)}")
            continue

        print(f"Loaded {len(data)} records from {path}")

        for idx, item in enumerate(data):
            try:
                doc_id = item['file']
                content = json.dumps({
                    'loc': item.get('loc'),
                    'sloc': item.get('sloc'),
                    'maintainability_index': item.get('maintainability_index'),
                    'avg_cyclomatic_complexity': item.get('avg_cyclomatic_complexity'),
                    'avg_cognitive_complexity': item.get('avg_cognitive_complexity'),
                    'long_functions_count': item.get('long_functions_count'),
                })
                embedding = embedding_model.encode(content).tolist()
                collection.upsert(
                    ids=[doc_id],
                    metadatas=[{
                        'path': doc_id,
                        'maintainability': item.get('maintainability_index'),
                        'complexity': item.get('avg_cyclomatic_complexity'),
                        'cognitive_complexity': item.get('avg_cognitive_complexity'),
                        'long_functions': item.get('long_functions_count'),
                    }],
                    embeddings=[embedding]
                )
                print(f"[{idx + 1}/{len(data)}] Ingested embedding for {doc_id}")
            except Exception as e:
                print(f"FAILED to ingest {item.get('file', '(no file)')}: {e}")

    print("Ingestion complete.")
    print(f"Final collection count: {collection.count()}")


def backup_file(path):
    backup_path = str(path) + ".bak"
    shutil.copy2(path, backup_path)
    print(f"Backup created: {backup_path}")
    return backup_path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Ingest code review reports into ChromaDB')
    parser.add_argument('reports', nargs='+', type=Path,
                        help='Paths to JSON report files')
    args = parser.parse_args()
    ingest_reports(args.reports)
