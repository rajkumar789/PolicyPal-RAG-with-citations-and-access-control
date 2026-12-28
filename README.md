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

## Deploy to Vercel

The Vercel build step downloads both retrieval models and generates `index/` from `data/`. The deployment bundles those generated files, so they do not need to be committed to Git. Vercel supports FastAPI as a Python Function; this project uses the [FastAPI framework preset](https://vercel.com/docs/frameworks/backend/fastapi).

Access control is demo-only: callers can choose the `X-User` header and claim the HR role. Use only public or test policy files until real authentication is added.

1. Push this project to GitHub and import the repository in Vercel.
2. In **Project Settings → Environment Variables**, add:
   - `OPENROUTER_API_KEY` — your OpenRouter key
   - `OPENROUTER_MODEL` — optional; defaults to `openrouter/free`
   - `VERCEL_SUPPORT_LARGE_FUNCTIONS` — set to `1` for this PyTorch based function bundle
3. Apply the variables to Preview and Production, then deploy.

The PyTorch and model files can exceed Vercel's standard Python function bundle size. Vercel documents Large Functions up to 5 GB for eligible projects with Fluid compute; see [function size limits](https://vercel.com/docs/functions/limitations). The first deployment also spends extra time downloading model files during the build.

After deployment, open the deployment URL. The browser UI is served at `/`, and policy questions are handled by `/ask`.

## Tests and retrieval evaluation

Run the access-control tests locally:

```bash
pip install -r requirements-dev.txt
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

