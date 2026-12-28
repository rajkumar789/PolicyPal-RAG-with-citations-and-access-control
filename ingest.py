import json, re
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer

MAX_CHARS = 500
ROOT = Path(__file__).resolve().parent
EMBEDDING_MODEL_ID = "BAAI/bge-small-en-v1.5"
EMBEDDING_MODEL_DIR = ROOT / "vercel-models" / "embedding"

def chunk_file(path):
    first, body = path.read_text(encoding="utf-8").split("\n", 1)
    if not first.startswith("access:"):
        raise ValueError(f"{path.name}: first line must be 'access' <group>")
    access = first.removeprefix("access:").strip()
    for section in re.split(r"(?m)^##", body):
        if not section.strip():
            continue
        title, _, text = section.partition(("\n"))
        buffer = ""
        for para in text.strip().split("\n\n"):
            if buffer and len(buffer) + len(para) > MAX_CHARS:
                yield {"sources": path.name, "title": title, "access": access, "text": buffer}
                buffer = ""
            buffer = f"{buffer}\n\n{para}".strip()
        if buffer:
            yield {"sources": path.name, "title": title, "access": access, "text": buffer}


def main():
    chunks = [c for p in sorted((ROOT / "data").glob("*.md")) for c in chunk_file(p)]
    model_ref = str(EMBEDDING_MODEL_DIR) if EMBEDDING_MODEL_DIR.is_dir() else EMBEDDING_MODEL_ID
    model = SentenceTransformer(model_ref)
    vectors = model.encode([f"{c['title']}\n{c['text']}" for c in chunks], normalize_embeddings=True)
    index_dir = ROOT / "index"
    index_dir.mkdir(exist_ok=True)
    np.save(index_dir / "vectors.npy", vectors)
    (index_dir / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    print(f"Indexed {len(chunks)} chunks")

if __name__ == "__main__":
    main()
