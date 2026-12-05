# ZimSovereign AI

On-premise intelligent data infrastructure for Zimbabwean institutions. Converts raw records into AI-ready datasets **without sending data to external AI APIs**.

Hackathon focus: Econet E-Novate 2026 — local ingest → (later) PII redaction → structured output → demo UI.

## Requirements

- Python 3.11+
- Docker + Docker Compose (recommended)
- Modest local hardware (16 GB RAM recommended for later model stages)

## Quick start (Docker)

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000  
- Docs: http://localhost:8000/docs  
- Demo UI: http://localhost:8501  

Process a sample:

```bash
curl -F "file=@samples/sample.txt" http://localhost:8000/v1/process
curl -X POST http://localhost:8000/v1/process/sample/sample_shona
```

## Local development

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
# second terminal:
streamlit run frontend/app.py
pytest
```

## Configuration

All paths load from the environment (see `.env.example`):

| Variable | Purpose |
|----------|---------|
| `MODEL_PATH` | Local model directory (no remote downloads in process path) |
| `DATA_PATH` | Working data directory |
| `OUTPUT_PATH` | Processed output directory |
| `SAMPLES_PATH` | Demo samples |
| `ALLOW_EXTERNAL_AI` | Must stay `false` |

## Current API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness |
| GET | `/config/public` | Non-secret local paths |
| GET | `/v1/samples` | Pre-loaded demo samples |
| POST | `/v1/process` | Upload PDF/DOCX/TXT/CSV → redacted AI-ready JSON |
| POST | `/v1/process/sample/{id}` | One-click sample run |
| GET | `/v1/download/{job_id}` | Fetch saved AI-ready record |

Response shape:

```json
{
  "filename": "sample.txt",
  "language": "und",
  "text": "... redacted with [PERSON_1] / [EMAIL_1] ...",
  "content_type": "text/plain",
  "redaction_report": {
    "entity_types": [{"entity_type": "EMAIL", "count": 1, "unique_placeholders": 1, "avg_confidence": 0.99}],
    "total_entities": 4,
    "note": "Original sensitive values are never included in this report."
  }
}
```

`language` is a placeholder until the indigenous-language epic lands. `text` is redacted; the report never includes original PII values.

## Sovereignty invariant

Inference and storage stay on-premise. The process path does not call external AI services. Setting `ALLOW_EXTERNAL_AI=true` prevents the app from starting.
