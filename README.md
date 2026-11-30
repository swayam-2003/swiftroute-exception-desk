# SwiftRoute Exception Desk

Human-in-the-loop dashboard for a small logistics team: surfaces **exceptions only**, explains why each delivery is flagged, and drafts **fact-grounded** customer replies (copy/paste — never auto-sent). Includes a cached **offline snapshot** when the API is unreachable.

## Quick start (local)

```powershell
# 1. Synthetic data (already committed; regenerate if needed)
python data/generate_seed.py

# 2. API
cd backend
pip install -r requirements.txt
$env:SWIFTROUTE_DATA_DIR = (Resolve-Path ../data)
$env:PYTHONPATH = "."
uvicorn app.main:app --reload --port 8000

# 3. UI (new terminal)
cd frontend
npm install
npm run dev
# open http://localhost:5173
```

## Docker

```powershell
cd swiftroute
python data/generate_seed.py
docker compose up --build
# open http://localhost:8080
```

## Tests

```powershell
cd backend
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"
pytest -p pytest -q

cd ../frontend
npm test
```

## Demo checklist (incognito)

1. Open the UI — summary shows ~500 total and a small exception count.
2. Click an exception — reasons listed; reply draft generated; **Copy reply** works.
3. Upload `data/deliveries.csv` — counts refresh.
4. Stop the API — refresh UI — cached snapshot banner appears (after at least one successful load).

## Optional AI polish

Set `OPENAI_API_KEY` (and optionally `OPENAI_BASE_URL`, `OPENAI_MODEL`) on the API. Without keys, templates are used.

## Architecture

- **Backend:** FastAPI, rule-based `ExceptionScorer`, `TemplateReplyDrafter` / optional `LlmReplyDrafter`, in-memory or SQLite repo.
- **Frontend:** React + Vite, localStorage snapshot for outages.

All customer and delivery data is **synthetic**.