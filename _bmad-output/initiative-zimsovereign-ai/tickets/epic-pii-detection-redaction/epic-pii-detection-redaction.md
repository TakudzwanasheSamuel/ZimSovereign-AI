---
tracker_id: ""
type: epic
title: "PII Detection & Context-Preserving Redaction"
parent: "initiative-zimsovereign-ai"
covers: ["CAP-2"]
okrs: ["OKR-2", "OKR-4"]
invariants: ["INV-1", "INV-2", "INV-3"]
sources:
  - "_bmad-output/initiative-zimsovereign-ai/initiative-zimsovereign-ai.md"
  - "docs/PRD (1).md"
  - "docs/Epics-and-Stories (1).md"
companions:
  - "docs/Architecture (1).md"
after: ["epic-core-local-pipeline-foundation"]
refined: true
risk: high
---

# PII Detection & Context-Preserving Redaction

## Description

Detect PII with a hybrid local approach and redact using typed stable placeholders so relationships stay useful while original values never appear in operator reports.

## Outcome

Operators get redacted text and a types/counts report with no original sensitive values exposed (OKR-2, INV-2, INV-3).

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-2 | PII redacted; context readable | None | Names, emails, phones, IDs redacted | Typed placeholders preserve relationships | Coreference stable | Sample review | S1 |
| OKR-4 | Local-only inference | None | Detection runs locally | No external AI APIs | Quantized/CPU path documented | Config + code | S1 |

## Invariants

- **INV-1 — Local only:** The system shall perform all inference and storage on-premise with no outbound calls to external AI services.
- **INV-2 — No PII in reports:** IF the operator views a redaction report, THEN the system shall show entity types, counts, and confidence only — never original sensitive values.
- **INV-3 — Typed stable placeholders:** The redactor shall replace each resolved entity with a typed placeholder that stays consistent for the same value across the document.

## Requirements

- **E02-REQ-01 — Hybrid detect:** WHEN text is processed, the detector shall find emails, phones, IDs, and person-like names with type, span, and confidence using local rules plus optional local NER.
- **E02-REQ-02 — Coreference resolve:** WHEN the same value appears multiple times, the resolver shall assign one stable placeholder id for that value.
- **E02-REQ-03 — Typed redact:** WHEN redaction runs, the redactor shall replace entities with typed placeholders and keep surrounding text intact.
- **E02-REQ-04 — Safe report:** WHEN a redaction report is returned, the system shall include entity types, counts, and confidence only — never original values.
- **E02-REQ-05 (OKR-2) — Sample quality:** WHEN the sample institutional document is processed, names, emails, phones, and IDs shall be redacted while remaining context stays readable.
- **E02-REQ-06 (OKR-4) — Local only:** The detection and redaction path shall perform no outbound calls to external AI services.

## Story Coverage Matrix

| Story | Chunky Vertical Slice | Requirements Covered | Binding Invariants | OKRs Moved |
| --- | --- | --- | --- | --- |
| **S1** | Process path redacts PII with stable typed placeholders and returns a safe report | E02-REQ-01..06 | INV-1, INV-2, INV-3 | OKR-2, OKR-4 |

## Done when

- Sample docs detect names, emails, phones, and IDs with type, span, and confidence.
- Same entity maps to the same placeholder across the document.
- Redacted output excludes original sensitive values; report shows types/counts only.

## Boundaries

- Non-goal: Full structuring/download packaging (Epic 3).
- Parked: Optional safe summary (FR-11) unless time remains.
- Decision: 2026-12-05 — Skip prd-epic; regex-first hybrid with optional local NER hook; standing approval.
- Decision: 2026-12-05 — Fold Epic 2 map stories into one chunky journey story.

## References

- parent — _bmad-output/initiative-zimsovereign-ai/initiative-zimsovereign-ai.md, CAP-2
- epic-map — docs/Epics-and-Stories (1).md, Epic 2
- architecture — docs/Architecture (1).md, Context-Aware PII Redaction Design

## Notes

- Assumption: Regex + heuristic name patterns ship first; NER model path configurable when weights exist locally.
