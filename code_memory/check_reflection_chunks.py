# check_reflection_chunks.py
from code_memory.embed_code import collection
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))


docs = collection.get(include=["metadatas", "documents"])

print("\nFiles found in metadata (reflection):")
reflection_chunks = [
    (meta, doc)
    for meta, doc in zip(docs["metadatas"], docs["documents"])
    if meta.get("file", "").replace("\\", "/").startswith("reflection/")
]

for meta, _ in reflection_chunks:
    print(" -", meta["file"])

print(f"\nTotal chunks from reflection/: {len(reflection_chunks)}")

if reflection_chunks:
    print("\nSample metadata:", reflection_chunks[0][0])
    print("\nFirst chunk:\n", reflection_chunks[0][1][:200])
