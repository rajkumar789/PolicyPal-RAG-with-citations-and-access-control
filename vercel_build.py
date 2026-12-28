from pathlib import Path

from huggingface_hub import snapshot_download

from ingest import main as build_index


ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "vercel-models"
MODELS = {
    "embedding": "BAAI/bge-small-en-v1.5",
    "reranker": "cross-encoder/ms-marco-MiniLM-L-6-v2",
}


def main():
    for name, repo_id in MODELS.items():
        snapshot_download(repo_id=repo_id, local_dir=MODEL_DIR / name)
    build_index()
    print("Prepared the PolicyPal index and model files for Vercel.")


if __name__ == "__main__":
    main()
