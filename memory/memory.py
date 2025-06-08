# memory/memory.py

import os
import json
from typing import List, Dict, Any

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

# ─── CONFIG ──────────────────────────────────────────────────
# Where to store your Chroma embedding database:
CHROMA_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")
# Which embedding model to use:
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
# ─────────────────────────────────────────────────────────────

# Initialize (or connect to) ChromaDB client using SQLite persistence:
_chroma_client = chromadb.Client(Settings(persist_directory=CHROMA_DIR))

# Create (or get) a collection named "memory_store"
try:
    collection = _chroma_client.get_collection("memory_store")
except chromadb.errors.NotFoundError:
    collection = _chroma_client.create_collection("memory_store")

# Load the embedding model:
_embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)


def _normalize_metadata(metadata: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert any list values in metadata to comma‑separated strings,
    and ensure all values are primitives (str, int, float, bool, or None).
    """
    normalized = {}
    for key, value in metadata.items():
        if isinstance(value, list):
            # Join list items into a single string
            normalized[key] = ", ".join(map(str, value))
        elif isinstance(value, (str, int, float, bool)) or value is None:
            normalized[key] = value
        else:
            # Fallback: convert other types to string
            normalized[key] = str(value)
    return normalized


def ingest_documents(docs: List[Dict[str, Any]]) -> None:
    """
    Ingests a list of documents into Chroma. Each document dict must have:
      - 'id': unique string
      - 'text': full text to embed
      - optional extra metadata keys (e.g. 'date', 'materials', etc.)
    If an 'id' already exists, it overwrites the old embedding.
    """
    ids = []
    texts = []
    metadatas = []

    for doc in docs:
        doc_id = doc["id"]
        doc_text = doc["text"]
        # Extract metadata, then normalize
        metadata = {k: v for k, v in doc.items() if k not in ("id", "text")}
        metadata = _normalize_metadata(metadata)

        ids.append(doc_id)
        texts.append(doc_text)
        metadatas.append(metadata)

    embeddings = _embedder.encode(texts, convert_to_numpy=True).tolist()
    collection.upsert(
        documents=texts,
        embeddings=embeddings,
        ids=ids,
        metadatas=metadatas,
    )


def query_similar(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Returns the top_k most similar documents to the given query.
    Each result is a dict with: 'id', 'document', 'distance', 'metadata'.
    """
    q_emb = _embedder.encode([query], convert_to_numpy=True).tolist()[0]
    results = collection.query(query_embeddings=[q_emb], n_results=top_k)
    output = []
    for idx in range(len(results["ids"][0])):
        output.append({
            "id": results["ids"][0][idx],
            "document": results["documents"][0][idx],
            "distance": results["distances"][0][idx],
            "metadata": results["metadatas"][0][idx]
        })
    return output


def ingest_from_folder(folder_path: str) -> None:
    """
    Reads all .json files in folder_path, expects each to be a JSON dict
    with keys 'id' and 'text' (plus optional metadata), then ingests them.
    Example JSON:
    {
      "id": "exp_2025-06-07_trial1",
      "text": "2025-06-07: Urea coated…",
      "date": "2025-06-07",
      "materials": ["urea", "polyacrylate"]
    }
    """
    docs_to_ingest = []
    for fname in os.listdir(folder_path):
        if fname.endswith(".json"):
            full = os.path.join(folder_path, fname)
            with open(full, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "id" in data and "text" in data:
                    docs_to_ingest.append(data)
    if docs_to_ingest:
        ingest_documents(docs_to_ingest)
