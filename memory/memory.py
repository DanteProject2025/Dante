# === memory/memory.py ===

import json
import os
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

try:
    import chromadb
    from chromadb.config import Settings
except Exception as e:
    chromadb = None  # type: ignore
    Settings = None  # type: ignore
    print(f"[ChromaDB] Not available: {e}")

try:
    from sentence_transformers import SentenceTransformer
except Exception as e:
    SentenceTransformer = None  # type: ignore
    print(f"[Embedding] sentence_transformers not available: {e}")

# ─── CONFIG ──────────────────────────────────────────────────
CHROMA_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
# ─────────────────────────────────────────────────────────────

collection = None
_embedder = None

if chromadb and Settings:
    try:
        _chroma_client = chromadb.Client(Settings(persist_directory=CHROMA_DIR))
        collection = _chroma_client.get_collection("memory_store")
    except Exception:
        try:
            print("[ChromaDB] Creating new collection: memory_store")
            collection = _chroma_client.create_collection("memory_store")
        except Exception as e:
            print(f"[ChromaDB] Initialization failed: {e}")
            collection = None
else:
    print("[ChromaDB] Skipping initialization (module missing)")

if SentenceTransformer:
    try:
        _embedder = SentenceTransformer(EMBEDDING_MODEL_NAME)
    except Exception as e:
        print(f"[Embedding] Failed to load model: {e}")
        _embedder = None
else:
    print("[Embedding] Skipping model load (module missing)")

MEMORY_DIR = os.path.dirname(__file__)
REFLECTION_FILE = os.path.join(MEMORY_DIR, "summaries.json")
CHAT_HISTORY_FILE = os.path.join(MEMORY_DIR, "chat_history.json")
REFLECTION_GOALS_FILE = os.path.join(MEMORY_DIR, "reflection_goals.json")
PROJECT_STATE_FILE = os.path.join(MEMORY_DIR, "project_state.json")
DEFAULT_PROJECT_STATE = {"current_project": "ai_psychology", "prior_projects": []}

# --- Project filter helpers -------------------------------------------------

CURRENT_PROJECT = "Dante"           # active psychological project
HISTORICAL_PROJECT = "urea"         # old fertilizer experiments


def _where_current_project() -> dict:
    """
    New-style Chroma where filter for: project == CURRENT_PROJECT AND archived == False

    Uses operator-first form required by newer Chroma versions:
    - each where dict must have exactly one operator: $eq, $and, $or, etc.
    """
    return {
        "$and": [
            {"$eq": {"project": CURRENT_PROJECT}},
            {"$eq": {"archived": False}},
        ]
    }


def _where_current_plus_historical() -> dict:
    """
    OR between:
      - current, non-archived Dante memories
      - archived urea memories
    """
    return {
        "$or": [
            _where_current_project(),
            {
                "$and": [
                    {"$eq": {"project": HISTORICAL_PROJECT}},
                    {"$eq": {"archived": True}},
                ]
            },
        ]
    }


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
            metadata.setdefault("project", "urea")
            metadata.setdefault("archived", True)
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

from typing import Any, Dict, List, Optional

def query_similar(
    query_text: str,
    top_k: int = 5,
    filters: Optional[Dict[str, Any]] = None,
    project: Optional[str] = None,
    archived: Optional[bool] = None,
    include_past: bool = False,
    include_historical: bool = False,
) -> List[Dict[str, Any]]:
    """
    Query the vector store for chunks similar to `query_text`.

    Backward compatible:

      - Old style:
          query_similar("...", top_k=5, filters={"project": "urea"})
      - New style:
          query_similar("...", top_k=5, project="dante_psychology", archived=False)
      - Historical context:
          include_past=True  OR  include_historical=True

    Returns: list of hits:
      [{"id": str, "document": str, "metadata": {...}}, ...]
    """

    # alias for older callers
    include_past = include_past or include_historical

    # ask Chroma for *more* than we need, then filter by metadata in Python
    n_fetch = max(top_k * 4, top_k)

    try:
        results = collection.query(
            query_texts=[query_text],
            n_results=n_fetch,
            # IMPORTANT: no `where=` at all; we filter post-hoc
        )
    except Exception as e:
        logger.warning(f"[Memory] query_similar failed: {e}")
        return []

    ids = results.get("ids", [[]])[0] or []
    docs = results.get("documents", [[]])[0] or []
    metas = results.get("metadatas", [[]])[0] or []

    hits: List[Dict[str, Any]] = []

    for _id, doc, meta in zip(ids, docs, metas):
        meta = meta or {}
        mproj = meta.get("project")
        march = meta.get("archived")

        keep = True

        # Simple filters dict equality (old style)
        if filters:
            for k, v in filters.items():
                if meta.get(k) != v:
                    keep = False
                    break

        # New-style explicit selectors
        if project is not None and mproj != project:
            keep = False
        if archived is not None and march is not None and march != archived:
            keep = False

        # Historical override: allow "urea" to sneak in if requested
        if not keep and include_past and mproj == "urea":
            keep = True

        if keep:
            hits.append(
                {
                    "id": _id,
                    "document": doc,
                    "metadata": meta,
                }
            )
            if len(hits) >= top_k:
                break

    return hits


    def _build_where_from_simple_dict(simple: Dict[str, Any]) -> Dict[str, Any]:
        """
        Turn a simple {"field": value, ...} dict into a Chroma operator-first filter.
        Example:
          {"project": "urea", "archived": False}
        ->  {"$and": [{"$eq":{"project":"urea"}}, {"$eq":{"archived": False}}]}
        """
        if not simple:
            return {}

        conds: List[Dict[str, Any]] = []
        for key, val in simple.items():
            conds.append({"$eq": {key: val}})

        if len(conds) == 1:
            return conds[0]
        return {"$and": conds}

    def _build_where(project_val: Optional[str], archived_val: Optional[bool]) -> Dict[str, Any]:
        base: Dict[str, Any] = {}
        if project_val is not None:
            base["project"] = project_val
        if archived_val is not None:
            base["archived"] = archived_val
        return _build_where_from_simple_dict(base)

    def _or_where(left: Dict[str, Any], right: Dict[str, Any]) -> Dict[str, Any]:
        if not left and not right:
            return {}
        if not left:
            return right
        if not right:
            return left
        return {"$or": [left, right]}

    # ---- Decide which filter style to use ----

    if filters is not None:
        # If caller passes an operator-first filter already ({"$and": [...]} etc),
        # just pass it through. Otherwise, convert it to operator-first.
        if any(k.startswith("$") for k in filters.keys()):
            where_filter = filters
        else:
            where_filter = _build_where_from_simple_dict(filters)
    else:
        # New API via project/archived/include_past
        if project is None and not include_past:
            current_proj = get_current_project()
            base_where = _build_where(current_proj, False if archived is None else archived)
        else:
            base_where = _build_where(project, archived)

        if include_past:
            past_where = _build_where("urea", True)
            where_filter = _or_where(base_where, past_where)
        else:
            where_filter = base_where

    # If we ended up with an empty dict, pass None to Chroma
    if not where_filter:
        where_arg = None
    else:
        where_arg = where_filter

    # ---- Query Chroma ----
    try:
        # If your collection is named differently, adjust `collection` here.
        results = collection.query(
            query_texts=[query_text],
            n_results=top_k,
            where=where_arg,
        )
    except Exception as e:
        logger.warning(f"[Memory] query_similar failed: {e}")
        return []

    ids = results.get("ids", [[]])[0] or []
    docs = results.get("documents", [[]])[0] or []
    metas = results.get("metadatas", [[]])[0] or []

    hits: List[Dict[str, Any]] = []
    for _id, doc, meta in zip(ids, docs, metas):
        hits.append(
            {
                "id": _id,
                "document": doc,
                "metadata": meta or {},
            }
        )
    return hits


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


def load_project_state() -> Dict[str, Any]:
    if os.path.exists(PROJECT_STATE_FILE):
        try:
            with open(PROJECT_STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "current_project" in data:
                    data.setdefault("prior_projects", [])
                    return data
        except Exception:
            pass
    return DEFAULT_PROJECT_STATE.copy()


def save_project_state(state: Dict[str, Any]) -> None:
    payload = {
        "current_project": state.get("current_project", DEFAULT_PROJECT_STATE["current_project"]),
        "prior_projects": state.get("prior_projects", []),
    }
    with open(PROJECT_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def get_current_project() -> str:
    return load_project_state().get("current_project", DEFAULT_PROJECT_STATE["current_project"])


def set_current_project(project_name: str) -> None:
    state = load_project_state()
    prior = state.get("prior_projects", [])
    current = state.get("current_project")
    if current and current != project_name and current not in prior:
        prior.append(current)
    state["current_project"] = project_name
    state["prior_projects"] = prior
    save_project_state(state)


def get_recent_reflections(project: str, limit: int = 3) -> List[Dict[str, Any]]:
    all_refs = load_reflections()
    filtered = [
        ref
        for ref in all_refs
        if ref.get("project", project) == project and not ref.get("archived", False)
    ]
    filtered = sorted(
        filtered, key=lambda r: r.get("timestamp", ""), reverse=False
    )
    return filtered[-limit:]


def save_reflection_entry(content, source="manual"):
    try:
        timestamp = datetime.now().isoformat()
        entry = {
            "timestamp": timestamp,
            "source": source,
            "content": content,
            "project": get_current_project(),
            "archived": False,
        }
        data = load_reflections()
        data.append(entry)
        with open(REFLECTION_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"[Memory] Saved reflection to {REFLECTION_FILE}")
    except Exception as e:
        print(f"[Memory] Failed to save reflection: {e}")


def save_concept_memory(text: str, metadata: Optional[Dict[str, Any]] = None) -> None:
    """
    Store a concept/goal/change statement in the vector store for later retrieval.
    """
    try:
        meta = _normalize_metadata(metadata or {})
        meta.setdefault("project", get_current_project())
        meta.setdefault("archived", False)
        doc_id = f"concept_{uuid.uuid4().hex}"
        embedding = _embedder.encode([text], convert_to_numpy=True).tolist()[0]
        collection.upsert(
            documents=[text],
            embeddings=[embedding],
            ids=[doc_id],
            metadatas=[meta],
        )
    except Exception as e:
        print(f"[Memory] Failed to save concept memory: {e}")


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
