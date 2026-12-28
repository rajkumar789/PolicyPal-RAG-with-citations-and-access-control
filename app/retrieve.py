import json, re
from pathlib import Path
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from app.access import allowed_ids

chunks = json.loads(Path("index/chunks.json").read_text(encoding="utf-8"))
vectors = np.load("index/vectors.npy")
embedder = SentenceTransformer("BAAI/bge-small-en-v1.5")
reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())

def full(i):
    return f"{chunks[i]['title']}\n{chunks[i]['text']}"

def retrieve(question, groups, k=4, min_score=-5.0):
    allowed = allowed_ids(chunks, groups)
    if not allowed:
        return []
    q = embedder.encode(question, normalize_embeddings=True)
    dense = sorted(allowed, key=lambda i: -float(vectors[i] @ q))[:20]
    scores = BM25Okapi([tokens(full(i)) for i in allowed]).get_scores(tokens(question))
    sparse = [ i for s, i in sorted(zip(scores, allowed), reverse=True) if s !=0][:20]

    fused = {}
    for ranking in (dense, sparse):
        for rank, i in enumerate(ranking, start=1):
            fused[i] =  fused.get(i, 0)+ 1/(60 + rank)
    candidates = sorted(fused, key=lambda i: fused[i], reverse=True)[:20]
    rerank = reranker.predict([(question, full(i)) for i in candidates])
    ranked = sorted(zip(rerank, candidates), reverse=True)
    return [chunks[i] for s, i in ranked[:k] if s >= min_score]
