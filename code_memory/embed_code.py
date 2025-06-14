# =============================
# file: code_memory/embed_code.py
# =============================
import os
import pathlib
import fnmatch
from typing import List

from chromadb import PersistentClient
from chromadb.utils import embedding_functions as ef
from sentence_transformers import SentenceTransformer

# ─── PATH SETUP ─────────────────────────────────────────────
ROOT = pathlib.Path(__file__).resolve().parents[1]
CODE_DIRS = [
    ROOT / "agent",
    ROOT / "memory",
    ROOT / "reflection",
]
CHROMA_DIR = ROOT / "code_memory" / "chroma_db"
CHROMA_DIR.mkdir(parents=True, exist_ok=True)  # ensure folder exists

print(f"[DEBUG] Root Directory: {ROOT}")
print(f"[DEBUG] Target Code Dirs: {CODE_DIRS}")
print(f"[DEBUG] Chroma DB Path: {CHROMA_DIR}")

# ─── EMBEDDING SETUP ─────────────────────────────────────────
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
st_model = SentenceTransformer(EMBED_MODEL_NAME)
embed_fn = ef.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL_NAME)

chroma = PersistentClient(path=str(CHROMA_DIR))
collection = chroma.get_or_create_collection(name="code_store", embedding_function=embed_fn)

# ─── SPLIT & INGEST ──────────────────────────────────────────
def split_code(code: str, max_len: int = 200) -> List[str]:
    blocks, cur = [], []
    for line in code.splitlines():
        if not line.strip():
            if cur:
                blocks.append("\n".join(cur))
                cur = []
        else:
            cur.append(line)
            if len(cur) >= max_len:
                blocks.append("\n".join(cur))
                cur = []
    if cur:
        blocks.append("\n".join(cur))
    return blocks

def ingest_repo():
    doc_ids, docs, metas = [], [], []

    print("\n[DEBUG] Starting indexing from dirs:", CODE_DIRS)

    for code_dir in CODE_DIRS:
        print(f"\n[DEBUG] Scanning directory: {code_dir}")
        for root, _, files in os.walk(code_dir):
            for fname in fnmatch.filter(files, "*.py"):
                path = pathlib.Path(root, fname)
                rel_path = path.relative_to(ROOT).as_posix()
                text = path.read_text(encoding="utf-8", errors="ignore").strip()
                if not text:
                    print(f"[DEBUG] Skipped {rel_path}, file is empty.")
                    continue

                chunks = split_code(text)
                print(f"[DEBUG] {len(chunks)} chunks from {rel_path}")
                for i, chunk in enumerate(chunks):
                    uid = f"{rel_path}::chunk{i}"
                    doc_ids.append(uid)
                    docs.append(chunk)
                    metas.append({
                        "source": "code",
                        "file": rel_path,
                        "chunk": i
                    })

    if docs:
        print(f"\n[DEBUG] Embedding and saving {len(docs)} chunks...")
        embeddings = st_model.encode(docs, convert_to_numpy=True).tolist()
        collection.upsert(ids=doc_ids, documents=docs, embeddings=embeddings, metadatas=metas)
        print("✅ [DEBUG] Ingestion complete.")
    else:
        print("⚠️ [DEBUG] No documents were ingested!")
collection = chroma.get_or_create_collection(
    name="code_store",
    embedding_function=embed_fn
)

if __name__ == "__main__":
    ingest_repo()
