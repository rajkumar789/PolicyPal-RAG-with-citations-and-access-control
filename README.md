# PolicyPal

PolicyPal is a small retrieval-augmented policy assistant. It filters policy chunks by access group before searching, then returns an answer with the sections used as sources.

## Architecture

![PolicyPal permission-aware RAG architecture](policypal-architecture.png)

## Requirements

- Python 3.13
- Docker Desktop (for the Docker workflow)
- An OpenRouter API key to generate answers

The first run downloads the embedding and reranking models from Hugging Face.

## Run locally

1. Create and activate a virtual environment:

   ```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   ```

   On Windows PowerShell, activate it with `.venv\Scripts\Activate.ps1`.

2. Install the dependencies and build the local search index:

   ```bash
   pip install -r requirements.txt
   python ingest.py
   ```

   The generated `index/` directory is ignored by Git. Rebuild it after changing files in `data/`.

3. Create your local environment file and add your OpenRouter key:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and replace the placeholder. Keep this file private; Git and Docker exclude it.

4. Start the API:

   ```bash
   set -a
   source .env
   set +a
   uvicorn app.api:app --reload
   ```

   Open <http://127.0.0.1:8000>.

## Run with Docker

Generate the ignored index first by following steps 1–2 above. Then, from the project root:

```bash
docker build -t policypal:local .
docker run --rm \
  --name policypal \
  --env-file .env \
  -p 127.0.0.1:8000:8000 \
  -v policypal-model-cache:/models \
  policypal:local
```

Open <http://localhost:8000>. The first container start downloads the models; the named volume caches them for later starts. Stop the foreground container with `Ctrl+C`.

## Tests and retrieval evaluation

Run the access-control tests locally:

```bash
python -m pytest
```

With the Docker container running, evaluate retrieval from the project root:

```bash
docker exec -i policypal python - < eval/evaluate.py
```

Current evaluation results use four answerable examples and one unanswerable example:

| Recall@4 | MRR | Empty retrieval for unanswerable |
| --- | --- | --- |
| 1.00 (4/4) | 1.00 | 1/1 (100%) |

This small set is a smoke check against the current policy files, not a broad quality benchmark.

## Project layout

- `app/` — FastAPI endpoints, retrieval, access filtering, and answer generation
- `data/` — Markdown policy files used to build the local index
- `eval/` — retrieval evaluation script
- `static/` — browser interface
- `tests/` — access-control tests
- `ingest.py` — builds `index/chunks.json` and `index/vectors.npy`

