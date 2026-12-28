import json
import re
from pathlib import Path


MAX_CHARS = 500
ROOT = Path(__file__).resolve().parent


def chunk_file(path):
    first, body = path.read_text(encoding="utf-8").split("\n", 1)
    if not first.startswith("access:"):
        raise ValueError(f"{path.name}: first line must be 'access: <group>'")
    access = first.removeprefix("access:").strip()

    for section in re.split(r"(?m)^##", body):
        if not section.strip():
            continue
        title, _, text = section.partition("\n")
        buffer = ""
        for para in text.strip().split("\n\n"):
            if buffer and len(buffer) + len(para) > MAX_CHARS:
                yield {"sources": path.name, "title": title.strip(), "access": access, "text": buffer}
                buffer = ""
            buffer = f"{buffer}\n\n{para}".strip()
        if buffer:
            yield {"sources": path.name, "title": title.strip(), "access": access, "text": buffer}


def main():
    chunks = [chunk for path in sorted((ROOT / "data").glob("*.md")) for chunk in chunk_file(path)]
    index_dir = ROOT / "index"
    index_dir.mkdir(exist_ok=True)
    (index_dir / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    print(f"Indexed {len(chunks)} policy chunks")


if __name__ == "__main__":
    main()
