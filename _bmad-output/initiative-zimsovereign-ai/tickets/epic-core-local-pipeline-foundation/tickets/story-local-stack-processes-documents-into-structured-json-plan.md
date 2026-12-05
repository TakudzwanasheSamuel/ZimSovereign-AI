---
title: 'Local stack processes documents into structured JSON'
type: feature
ticket: '1'
created: '2026-12-05'
status: built
baseline_revision: 'NO_VCS'
route: oneshot
route_source: pinned
risk: medium
review: quick
review_source: pinned
lenses_ran: ["quick"]
review_loop_iteration: 0
context:
  - docs/Architecture (1).md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Traces:** E01-REQ-01, E01-REQ-02, E01-REQ-03, E01-REQ-04, E01-REQ-05, INV-1, INV-4, INV-5, OKR-1, OKR-4

**Problem:** The repo has no application code yet. Judges and developers need a local FastAPI stack that starts with Docker Compose, loads config from the environment, extracts text from supported uploads, and returns structured JSON without calling external AI APIs.

**Approach:** Scaffold a Python FastAPI app with env-based config, document loaders for PDF/DOCX/TXT/CSV, a process upload endpoint, Dockerfile + Compose, README, and tests covering happy path and unsupported types.

</frozen-after-approval>

## Implementation Notes

Oneshot: greenfield scaffold is a single cohesive journey; plan tasks live in the implementer pass.
- Created FastAPI app under `app/` with env Settings, loader for PDF/DOCX/TXT/CSV, `/v1/process`, `/health`, `/config/public`.
- `ALLOW_EXTERNAL_AI=true` refuses app boot (INV-1).
- Language field returns placeholder `und` until Epic 4.
- Pinned `pymupdf<2` to avoid heavy optional deps; pytest: 10 passed after review patches.
- Review patches: DOCX table text, corrupt upload → 400, PDF/DOCX/env tests, pyproject pin align.
- Docker Compose not verified here — deferred until Docker Desktop is running.

## Plan Change Log

## Review Triage Log

- 2026-12-05 quick: 6 findings — patched PDF/DOCX/env tests, DOCX tables, corrupt upload 400, pyproject pin; deferred Docker engine verification (E01-REQ-05).
  - medium/patch — missing PDF/DOCX tests (E01-REQ-01) → added
  - medium/patch — env config not measured (E01-REQ-03) → added Settings env test
  - medium/defer — Docker Compose unreachable on build host (E01-REQ-05/OKR-1)
  - medium/patch — DOCX tables omitted → extract table cells
  - medium/patch — corrupt PDF/DOCX → 500 → map to 400
  - low/patch — pyproject pymupdf upper bound drift → aligned with requirements.txt

## Verification

**Commands:**
- `pytest` -- expected: all tests pass for upload happy path and unsupported type rejection
- `docker compose up --build -d` then health/docs curl -- expected: API reachable

**Manual checks (if no CLI):**
- POST a TXT sample returns JSON with `filename`, `language`, and `text`
- POST an `.exe` returns 4xx naming allowed types
