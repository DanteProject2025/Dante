# === memory/memory.py ===

import json
import os
from datetime import datetime
from typing import Any, Dict, List

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

# ─── CONFIG ──────────────────────────────────────────────────
CHROMA_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
# ─────────────────────────────────────────────────────────────

# Initialize ChromaDB client
try:
    _chroma_client = chromadb.Client(Settings(persist_directory=CHROMA_DIR))
    collection = _chroma_client.get_collection("memory_store")
except chromadb.errors.NotFoundError:
    print("[ChromaDB] Creating new collection: memory_store")
    collection = _chroma_client.create_collection("memory_store")
except Exception as e:
    print(f"[ChromaDB] Initialization failed: {e}")
    raise

# Load embedding model
try:
    _embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)
except Exception as e:
    print(f"[Embedding] Failed to load model: {e}")
    raise

MEMORY_DIR = os.path.dirname(__file__)
REFLECTION_FILE = os.path.join(MEMORY_DIR, "summaries.json")
CHAT_HISTORY_FILE = os.path.join(MEMORY_DIR, "chat_history.json")
REFLECTION_GOALS_FILE = os.path.join(MEMORY_DIR, "reflection_goals.json")


def _normalize_metadata(metadata: Dict[str, Any]) -> Dict[str, Any]:
    normalized = {}
    for key, value in metadata.items():
        if isinstance(value, list):
            normalized[key] = ", ".join(map(str, value))
        elif isinstance(value, (str, int, float, bool)) or value is None:
            normalized[key] = value
        else:
            normalized[key] = str(value)
    return normalized


def ingest_documents(docs: List[Dict[str, Any]]) -> None:
    try:
        ids, texts, metadatas = [], [], []
        for doc in docs:
            doc_id = doc["id"]
            doc_text = doc["text"]
            metadata = _normalize_metadata(
                {k: v for k, v in doc.items() if k not in ("id", "text")}
            )
            ids.append(doc_id)
            texts.append(doc_text)
            metadatas.append(metadata)

        embeddings = _embedder.encode(texts, convert_to_numpy=True).tolist()
        collection.upsert(
            documents=texts, embeddings=embeddings, ids=ids, metadatas=metadatas
        )
        print(f"[Memory] Ingested {len(docs)} documents into vectorstore")
    except Exception as e:
        print(f"[Memory] Failed to ingest documents: {e}")


def query_similar(query: str, top_k: int = 3) -> List[Dict[str, Any]]:
    try:
        q_emb = _embedder.encode([query], convert_to_numpy=True).tolist()[0]
        results = collection.query(query_embeddings=[q_emb], n_results=top_k)
        output = []
        for idx in range(len(results["ids"][0])):
            output.append(
                {
                    "id": results["ids"][0][idx],
                    "document": results["documents"][0][idx],
                    "distance": results["distances"][0][idx],
                    "metadata": results["metadatas"][0][idx],
                }
            )
        return output
    except Exception as e:
        print(f"[Memory] Query failed: {e}")
        return []


def ingest_from_folder(folder_path: str) -> None:
    try:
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
    except Exception as e:
        print(f"[Memory] Failed to ingest folder: {e}")


def save_reflection_entry(content, source="manual"):
    try:
        timestamp = datetime.now().isoformat()
        entry = {"timestamp": timestamp, "source": source, "content": content}
        data = load_reflections()
        data.append(entry)
        with open(REFLECTION_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"[Memory] Saved reflection to {REFLECTION_FILE}")
    except Exception as e:
        print(f"[Memory] Failed to save reflection: {e}")


def load_reflections():
    try:
        if os.path.exists(REFLECTION_FILE):
            with open(REFLECTION_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return []
    except Exception as e:
        print(f"[Memory] Failed to load reflections: {e}")
        return []


def update_goals_from_reflection(reflection_text):
    try:
        goals = {
            "last_updated": datetime.now().isoformat(),
            "notes": reflection_text.strip()[:1000],
        }
        with open(REFLECTION_GOALS_FILE, "w", encoding="utf-8") as f:
            json.dump(goals, f, indent=2)
        print(f"[Memory] Updated reflection goals in {REFLECTION_GOALS_FILE}")
    except Exception as e:
        print(f"[Memory] Failed to update goals: {e}")


def save_emotional_trace(emotion: str, context_excerpt: str) -> None:
    """
    Persist an emotional trace to disk so it can be recalled in future reflections.

    :param emotion: one of the recognized emotion labels (e.g., "joy", "anger", etc.)
    :param context_excerpt: a short snippet of text around where the emotion was detected
    """
    trace_dir = os.path.dirname(__file__)
    trace_path = os.path.join(trace_dir, "emotional_traces.json")
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "emotion": emotion,
        "context_excerpt": context_excerpt,
    }

    # Load existing traces
    traces: List[Dict[str, Any]] = []
    if os.path.exists(trace_path):
        try:
            with open(trace_path, "r", encoding="utf-8") as f:
                traces = json.load(f)
        except (json.JSONDecodeError, IOError):
            traces = []

    # Append and save
    traces.append(entry)
    with open(trace_path, "w", encoding="utf-8") as f:
        json.dump(traces, f, indent=2)
