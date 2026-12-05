---
id: 1
type: story
title: "Local stack processes documents into structured JSON"
parent: epic-core-local-pipeline-foundation
covers: [E01-REQ-01, E01-REQ-02, E01-REQ-03, E01-REQ-04, E01-REQ-05]
okrs: [OKR-1, OKR-4]
invariants: [INV-1, INV-4, INV-5]
context: [docs/Architecture (1).md]
after: []
refined: true
hitl: false
risk: medium
---

# Local stack processes documents into structured JSON

## Description

An operator starts the local FastAPI stack with Docker Compose and processes a supported document into structured JSON with filename, language tag, and extracted text. Unsupported types fail with a clear error.

## Requirements

- **E01-REQ-01 — Process supported upload:** WHEN an operator submits a PDF, DOCX, TXT, or CSV file, the API shall return structured JSON with filename, language tag, and extracted text.
- **E01-REQ-02 — Reject unsupported type:** IF the upload file type is unsupported, THEN the API shall respond with a clear client error naming allowed types.
- **E01-REQ-03 — Local model config:** WHEN the service starts, the system shall load model and data paths from environment configuration without secrets in code.
- **E01-REQ-04 (OKR-4) — No external AI:** The process path shall perform no outbound calls to external AI services.
- **E01-REQ-05 (OKR-1) — One-command start:** WHEN an operator runs Docker Compose, the FastAPI service shall become reachable for processing requests.

## Invariants & Boundaries

- Binding invariants: `INV-1` (Local only), `INV-4` (Configurable secrets), `INV-5` (Unsupported uploads)
- Must not change: No PII detection, redaction, or frontend UI in this story.

## Verification

| Case / ID | Input / Condition | Expected Observable Output | Check Method |
| --- | --- | --- | --- |
| E01-REQ-05 | `docker compose up` | FastAPI health or docs endpoint reachable | Manual / curl |
| E01-REQ-01 | POST TXT sample upload | JSON with filename, language, text | API test |
| E01-REQ-01 | POST PDF or DOCX sample | JSON with non-empty extracted text | API test |
| E01-REQ-02 | POST `.exe` or unknown type | 4xx naming allowed types | Negative API test |
| E01-REQ-03 | Service start with `.env` paths | Config reflects env model/data paths | Unit / startup check |
| E01-REQ-04 | Process path review | No external AI HTTP clients invoked | Code review / test stub |

Verify: `docker compose up` brings the API up; POST a TXT sample returns JSON with filename, language, and text; an `.exe` upload returns a clear 4xx naming allowed types.

## References

- parent — _bmad-output/initiative-zimsovereign-ai/tickets/epic-core-local-pipeline-foundation/epic-core-local-pipeline-foundation.md, Requirements
- architecture — docs/Architecture (1).md, Backend stack and data flow

## Notes

- Decision: 2026-12-05 — Standing approval; refined story accepted for build.
- Assumption: Language tag may be placeholder `und` until Epic 4.
