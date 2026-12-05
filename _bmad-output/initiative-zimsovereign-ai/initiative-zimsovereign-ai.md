---
tracker_id: ""
type: initiative
title: "ZimSovereign AI — on-premise data sovereignty demo"
parent: ""
covers: []
okrs: ["OKR-1", "OKR-2", "OKR-3", "OKR-4", "OKR-5"]
sources:
  - "docs/PRD (1).md"
  - "docs/Epics-and-Stories (1).md"
companions:
  - "docs/Architecture (1).md"
after: []
risk: medium
---

# ZimSovereign AI — on-premise data sovereignty demo

## Description

Institutions in Zimbabwe can turn raw records and local-language content into AI-ready datasets without sending data off-premises. This initiative delivers a hackathon-ready end-to-end local pipeline and demo for Econet E-Novate 2026.

## Outcome

A judge or operator runs a local demo that ingest → redacts PII with typed placeholders → structures output, and leaves with a runnable GitHub repo that proves data sovereignty.

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Children |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-1 | End-to-end demo on sample institutional document | None | Pipeline completes and returns redacted structured output | Demo runs in under 5 minutes for a non-expert | Judges grasp sovereignty value in under 3 minutes | Manual demo walkthrough | CAP-1, CAP-3, CAP-5 |
| OKR-2 | PII redacted; context still readable | None | Names, emails, phones, IDs redacted on samples | Typed placeholders preserve relationships | Coreference stable across document | Sample document review | CAP-2 |
| OKR-3 | Indigenous-language sample handled | None | At least one Shona or Ndebele sample tagged and coherent | Language tag correct; terms preserved | Both languages demonstrated | Sample run + language tag | CAP-4 |
| OKR-4 | Local-only inference | None | No external AI API calls in demo path | Config enforces local model paths | Documented hardware path for modest CPU | Code review + config check | CAP-1, CAP-2 |
| OKR-5 | Submission readiness | None | GitHub runnable with README | Docker Compose starts full stack | Devpost linked with demo URL/instructions | Repo + Devpost checklist | CAP-5 |

## Capabilities

| ID | Capability / Workstream | Owning Children | OKRs Moved |
| --- | --- | --- | --- |
| CAP-1 | Core local pipeline foundation — FastAPI loads documents and returns structured JSON | E01 | OKR-1, OKR-4 |
| CAP-2 | Hybrid PII detection and context-preserving typed-placeholder redaction with operator report | E02 | OKR-2, OKR-4 |
| CAP-3 | Cleaning, structuring, and downloadable AI-ready output plus demo samples | E03 | OKR-1 |
| CAP-4 | Language detection and basic Shona/Ndebele handling | E04 | OKR-3 |
| CAP-5 | Local frontend demo UI, API surface, Docker packaging, and submission readiness | E05 | OKR-1, OKR-5 |

## Invariants

- **INV-1 — Local only:** The system shall perform all inference and storage on-premise with no outbound calls to external AI services.
- **INV-2 — No PII in reports:** IF the operator views a redaction report, THEN the system shall show entity types, counts, and confidence only — never original sensitive values.
- **INV-3 — Typed stable placeholders:** The redactor shall replace each resolved entity with a typed placeholder that stays consistent for the same value across the document.
- **INV-4 — Configurable secrets:** The system shall keep secrets out of code and load model paths and PII rules from configuration.
- **INV-5 — Unsupported uploads:** IF an upload is an unsupported file type, THEN the system shall reject it with a clear error.

## Done when

- A sample institutional-style document completes the full local pipeline and yields downloadable AI-ready JSON (OKR-1).
- Sample PII is redacted with readable context and stable placeholders; report shows types/counts only (OKR-2, INV-2, INV-3).
- At least one indigenous-language sample is processed with a language tag and coherent output (OKR-3).
- Demo stack starts locally (Docker Compose or documented equivalent); no external AI APIs used (OKR-4, INV-1).
- GitHub repo is runnable with README; Devpost can link repo and demo instructions (OKR-5).

## Boundaries

- Non-goal: Full production multi-tenant SaaS.
- Non-goal: Training new foundation models from scratch.
- Non-goal: Real-time streaming of millions of documents.
- Non-goal: Cloud deployment or external API calls for inference.
- Parked (Could): Audit log of processing steps (FR-10) — include only if time remains.
- Parked (Could): Type-preserving pseudonyms / optional safe summary (FR-11) — optional after Must path.
- Touch point: Local Hugging Face / PyTorch / optional CAIMEX models — configured via env; owner: CAP-1 / CAP-2.
- Touch point: Streamlit or lightweight HTML/JS frontend — owner: CAP-5.

## References

- prd — docs/PRD (1).md, Functional Requirements FR-1..FR-12 and Non-Goals
- epic-map — docs/Epics-and-Stories (1).md, Epic 1..5
- architecture — docs/Architecture (1).md, stack and data flow

## Notes

- Assumption: Hackathon stakes; Streamlit is acceptable for the demo UI unless we choose HTML/JS later.
- Assumption: Hybrid detector may ship regex-first with a local NER path; optional small LLM is best-effort on available hardware.
- Decision: 2026-12-05 — Adopt user-supplied PRD, Architecture, and Epics drafts as sources of truth without reopening product discovery.
- Decision: 2026-12-05 — Epic cut approved verbatim from Epics-and-Stories (E01–E05); standing approval for refine/build gates.
- Open question: Exact local NER model weights and whether CAIMEX is available on demo hardware (owner: implementer at Epic 2).
