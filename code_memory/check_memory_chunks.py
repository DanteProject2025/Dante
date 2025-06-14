from pathlib import Path

from chromadb import PersistentClient
from chromadb.utils import embedding_functions as ef

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
embed_fn = ef.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL_NAME)

CHROMA_DIR = Path(__file__).parent / "chroma_db"
client = PersistentClient(path=str(CHROMA_DIR))
collection = client.get_or_create_collection(
    name="code_store", embedding_function=embed_fn
)

# List everything
docs = collection.get(include=["metadatas", "documents"])
print("\nFiles found in metadata:\n")
for meta in docs["metadatas"]:
    print(" -", meta.get("file", "UNKNOWN"))

# Match memory.py exactly
memory_chunks = [
    (meta, doc)
    for meta, doc in zip(docs["metadatas"], docs["documents"])
    if meta.get("file", "").endswith("memory/memory.py")
]

print(f"\nTotal chunks from memory.py: {len(memory_chunks)}")
if memory_chunks:
    print("\nSample metadata:\n", memory_chunks[0][0])
    print("\nFirst chunk:\n", memory_chunks[0][1][:200])
