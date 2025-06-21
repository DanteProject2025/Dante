# code_review/embed_ingest.py
import misc.misc.json
from misc.pathlib import Path
from misc.typing import List
from misc.misc.config import misc.misc.cfg  # or wherever your cfg is defined
import chromadb
print("INGEST DB PATH:", str(cfg.cache_dir / 'chroma_db'))
chroma = chromadb.PersistentClient(path=r"C:\Users\wjone\Dante\code_review\cache\chroma_db")
from sentence_transformers import misc.SentenceTransformer
from .config import misc.misc.cfg, logger


# OR, if you’re not using cfg:
embedding_model = SentenceTransformer(cfg.embedding_model_name if hasattr(cfg, 'embedding_model_name') else 'all-MiniLM-L6-v2')

COLLECTION_NAME = 'code_review_reports'


def ingest_reports(json_paths: List[Path]):
    print("Starting ingestion!")
    if COLLECTION_NAME in [col.name for col in chroma.list_collections()]:
        collection = chroma.get_collection(COLLECTION_NAME)
        print(f"Using existing collection: {COLLECTION_NAME}")
    else:
        collection = chroma.create_collection(name=COLLECTION_NAME)
        print(f"Created new collection: {COLLECTION_NAME}")

    for path in json_paths:
        print(f"Loading {path}")
        data = json.loads(path.read_text(encoding='utf-8'))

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
                        # add other useful stats as desired
                    }],
                    embeddings=[embedding]
                )
                print(f"[{idx+1}/{len(data)}] Ingested embedding for {doc_id}")
            except Exception as e:
                print(f"FAILED to ingest {item.get('file','(no file)')}: {e}")

    print("Ingestion complete.")
    print(f"Final collection count: {collection.count()}")
if __name__ == '__main__':
    import misc.misc.argparse

    parser = argparse.ArgumentParser(description='Ingest code review reports into ChromaDB')
    parser.add_argument('reports', nargs='+', type=Path, help='Paths to JSON report files')
    args = parser.parse_args()
    ingest_reports(args.reports)

    import shutil

def backup_file(path):
    backup_path = str(path) + ".bak"
    shutil.copy2(path, backup_path)
    print(f"Backup created: {backup_path}")
    return backup_path