import json, re
from pathlib import Path
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from app.access import allowed_ids

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "vercel-models"
EMBEDDING_MODEL_ID = "BAAI/bge-small-en-v1.5"
RERANKER_MODEL_ID = "cross-encoder/ms-marco-MiniLM-L-6-v2"

chunks = json.loads((ROOT / "index" / "chunks.json").read_text(encoding="utf-8"))
vectors = np.load(ROOT / "index" / "vectors.npy")
embedding_path = MODEL_DIR / "embedding"
reranker_path = MODEL_DIR / "reranker"
embedder = SentenceTransformer(str(embedding_path) if embedding_path.is_dir() else EMBEDDING_MODEL_ID)
reranker = CrossEncoder(str(reranker_path) if reranker_path.is_dir() else RERANKER_MODEL_ID)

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
