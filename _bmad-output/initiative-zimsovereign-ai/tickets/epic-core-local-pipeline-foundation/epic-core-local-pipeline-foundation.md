---
tracker_id: ""
type: epic
title: "Core Local Pipeline Foundation"
parent: "initiative-zimsovereign-ai"
covers: ["CAP-1"]
okrs: ["OKR-1", "OKR-4"]
invariants: ["INV-1", "INV-4", "INV-5"]
sources:
  - "_bmad-output/initiative-zimsovereign-ai/initiative-zimsovereign-ai.md"
  - "docs/PRD (1).md"
  - "docs/Epics-and-Stories (1).md"
companions:
  - "docs/Architecture (1).md"
after: []
refined: true
risk: medium
---

# Core Local Pipeline Foundation

## Description

Stand up the local FastAPI service that loads documents, applies local-only configuration, and returns structured JSON so later epics can plug in redaction and structuring.

## Outcome

A developer starts the stack with one command and processes a supported file into structured JSON with metadata (OKR-1, OKR-4).

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | End-to-end demo foundation | None | Process endpoint returns JSON for a sample file | Stack starts via Docker Compose | README enables non-expert setup | Manual run | S1 |
| OKR-4 | Local-only inference config | None | Model paths load from env; no external AI calls | Documented local-only config | Hardware notes in README | Config + code check | S1 |

## Invariants

- **INV-1 — Local only:** The system shall perform all inference and storage on-premise with no outbound calls to external AI services.
- **INV-4 — Configurable secrets:** The system shall keep secrets out of code and load model paths and PII rules from configuration.
- **INV-5 — Unsupported uploads:** IF an upload is an unsupported file type, THEN the system shall reject it with a clear error.

## Requirements

- **E01-REQ-01 — Process supported upload:** WHEN an operator submits a PDF, DOCX, TXT, or CSV file, the API shall return structured JSON with filename, language tag, and extracted text.
- **E01-REQ-02 — Reject unsupported type:** IF the upload file type is unsupported, THEN the API shall respond with a clear client error naming allowed types.
- **E01-REQ-03 — Local model config:** WHEN the service starts, the system shall load model and data paths from environment configuration without secrets in code.
- **E01-REQ-04 (OKR-4) — No external AI:** The process path shall perform no outbound calls to external AI services.
- **E01-REQ-05 (OKR-1) — One-command start:** WHEN an operator runs Docker Compose, the FastAPI service shall become reachable for processing requests.

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| **S1** | Local stack boots and processes a supported document into structured JSON | E01-REQ-01, E01-REQ-02, E01-REQ-03, E01-REQ-04, E01-REQ-05 | INV-1, INV-4, INV-5 | OKR-1, OKR-4 |

## Done when

- `docker compose up` starts the FastAPI service (E01-REQ-05).
- Supported uploads return extracted text in structured JSON (E01-REQ-01).
- Unsupported types return a clear error (E01-REQ-02, INV-5).
- Config loads local paths from environment; process path stays local-only (E01-REQ-03, E01-REQ-04, INV-1, INV-4).

## Boundaries

- Non-goal: PII detection or redaction (Epic 2).
- Non-goal: Frontend UI (Epic 5).
- Non-goal: Language detection quality beyond a placeholder language tag (Epic 4).
- Touch point: Local model path config — prepared here; loaded by later epics.

## References

- parent — _bmad-output/initiative-zimsovereign-ai/initiative-zimsovereign-ai.md, CAP-1
- epic-map — docs/Epics-and-Stories (1).md, Epic 1
- architecture — docs/Architecture (1).md, Backend stack

## Notes

- Decision: 2026-12-05 — User standing approval to refine and build without per-gate prompts.
- Decision: 2026-12-05 — Skip prd-epic; parent PRD + Architecture + Epics settle Epic 1 for hackathon stakes.
- Decision: 2026-12-05 — Fold Epic 1's three map stories into one chunky journey story (scaffold + loader + formatter).
- Assumption: CSV support included with FR-1 Must.
