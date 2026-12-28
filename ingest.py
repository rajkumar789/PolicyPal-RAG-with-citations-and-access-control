import json, re
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer

MAX_CHARS = 500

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
    chunks = [c for p in sorted(Path("data").glob("*md")) for c in chunk_file(p)]
    model = SentenceTransformer("BAAI/bge-small-en-v1.5")
    vectors = model.encode([f"{c['title']}\n{c['text']}" for c in chunks], normalize_embeddings=True)
    Path("index").mkdir(exist_ok=True)
    np.save("index/vectors.npy", vectors)
    Path("index/chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    print(f"Indexed {len(chunks)} chunks")

if __name__ == "__main__":
    main()