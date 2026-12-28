import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

from app.access import allowed_ids


ROOT = Path(__file__).resolve().parents[1]
chunks = json.loads((ROOT / "index" / "chunks.json").read_text(encoding="utf-8"))

ALIASES = {
    "stole": "steal",
    "stolen": "steal",
    "stealing": "steal",
    "computer": "laptop",
    "computers": "laptop",
    "locked": "lock",
    "locking": "lock",
    "accounts": "account",
    "days": "day",
    "holidays": "holiday",
    "ill": "sick",
}
STOP_WORDS = {"a", "an", "and", "are", "as", "do", "for", "how", "i", "is", "it", "of", "the", "to", "what", "when", "who", "you"}


def tokens(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [ALIASES.get(word, word) for word in words if word not in STOP_WORDS]


def retrieve(question, groups, k=4, min_score=0.0):
    allowed = allowed_ids(chunks, groups)
    if not allowed:
        return []

    allowed_chunks = [chunks[i] for i in allowed]
    corpus = [tokens(f"{chunk['title']}\n{chunk['text']}") for chunk in allowed_chunks]
    scores = BM25Okapi(corpus).get_scores(tokens(question))
    ranked = sorted(zip(scores, allowed_chunks), key=lambda item: item[0], reverse=True)
    return [chunk for score, chunk in ranked[:k] if score > min_score]
