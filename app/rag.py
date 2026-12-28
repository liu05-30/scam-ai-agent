"""Local Chroma vector search using deterministic character n-grams.
No remote embedding calls or downloads. Not a semantic transformer.
"""
import hashlib
import json
import math
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIM = 2048

def embedding(text: str) -> list[float]:
    # Word tokens + overlapping CJK/Latin character bigrams/trigrams.
    clean = re.sub(r"[^\w]", "", text.lower())
    features = re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]", text.lower())
    features += [clean[i:i+n] for n in (2, 3) for i in range(len(clean)-n+1)]
    vec = [0.0] * DIM
    for token in features:
        h = int.from_bytes(hashlib.blake2b(token.encode(), digest_size=4).digest(), "big")
        vec[h % DIM] += 1.0 if len(token) > 1 else 0.25
    norm = math.sqrt(sum(v*v for v in vec)) or 1
    return [v/norm for v in vec]

@lru_cache(maxsize=1)
def collection():
    import chromadb
    from chromadb.config import Settings
    rows = json.loads((ROOT / "data/knowledge.json").read_text(encoding="utf-8"))
    client = chromadb.Client(Settings(anonymized_telemetry=False))
    col = client.get_or_create_collection("fraud_kb", embedding_function=None,
                                          metadata={"hnsw:space":"cosine"})
    col.upsert(ids=[r["id"] for r in rows], documents=[r["text"] for r in rows],
               metadatas=[{"title":r["title"]} for r in rows],
               embeddings=[embedding(r["title"]+" "+r["text"]) for r in rows])
    return col

def retrieve(query: str, k: int = 3) -> list[dict]:
    col = collection()
    result = col.query(query_embeddings=[embedding(query)], n_results=min(k, col.count()),
                       include=["documents","metadatas","distances"])
    return [{"id":i,"title":m["title"],"text":d,"distance":round(float(s),4),
             "source":f"data/knowledge.json#{i}"}
            for i,m,d,s in zip(result["ids"][0],result["metadatas"][0],
                                result["documents"][0],result["distances"][0])]
