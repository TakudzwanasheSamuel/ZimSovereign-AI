---
tracker_id: ""
type: epic
title: "Frontend Demo UI, Packaging & Submission"
parent: "initiative-zimsovereign-ai"
covers: ["CAP-5"]
okrs: ["OKR-1", "OKR-5"]
invariants: ["INV-1", "INV-2"]
sources:
  - "_bmad-output/initiative-zimsovereign-ai/initiative-zimsovereign-ai.md"
  - "docs/Epics-and-Stories (1).md"
companions:
  - "docs/Architecture (1).md"
after: ["epic-cleaning-structuring-output"]
refined: false
risk: medium
---

# Frontend Demo UI, Packaging & Submission

## Description

Deliver a local browser demo UI, stable API endpoints, one-command Docker packaging, and a submission-ready GitHub/Devpost path for judges.

## Outcome

A non-expert runs the full demo in under five minutes from a local browser and judges can access a clean repo (OKR-1, OKR-5).

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | Judge-friendly demo UX | None | Upload/sample/progress/report/download works | One-click sample | Sovereignty story clear in 3 minutes | Demo walkthrough | TBD |
| OKR-5 | Submission readiness | None | Runnable GitHub + README | Compose starts full stack | Devpost fields filled | Checklist | TBD |

## Invariants

- **INV-1 — Local only:** The system shall perform all inference and storage on-premise with no outbound calls to external AI services.
- **INV-2 — No PII in reports:** IF the operator views a redaction report, THEN the system shall show entity types, counts, and confidence only — never original sensitive values.

## Done when

- Frontend drives upload, sample, progress, report, and download against local backend.
- Docker Compose starts backend and frontend; README covers setup and hardware.
- Repo is push-ready for GitHub/Devpost linkage.

## Boundaries

- Non-goal: Multi-tenant SaaS UI.
- Waits on epic-cleaning-structuring-output because: downloadable output and demo samples.
- Parked: FR-10 audit log UI unless time remains.

## References

- parent — _bmad-output/initiative-zimsovereign-ai/initiative-zimsovereign-ai.md, CAP-5
- epic-map — docs/Epics-and-Stories (1).md, Epic 5

## Notes

- Assumption: Streamlit acceptable for hackathon demo UI.
