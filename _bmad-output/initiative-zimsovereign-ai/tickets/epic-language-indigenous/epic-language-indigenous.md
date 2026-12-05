---
tracker_id: ""
type: epic
title: "Language Handling & Indigenous Content"
parent: "initiative-zimsovereign-ai"
covers: ["CAP-4"]
okrs: ["OKR-3"]
invariants: ["INV-1"]
sources:
  - "_bmad-output/initiative-zimsovereign-ai/initiative-zimsovereign-ai.md"
  - "docs/Epics-and-Stories (1).md"
companions:
  - "docs/Architecture (1).md"
after: ["epic-core-local-pipeline-foundation"]
refined: false
risk: medium
---

# Language Handling & Indigenous Content

## Description

Make the pipeline aware of English, Shona, and Ndebele so Zimbabwean content is tagged and preserved through cleaning and redaction.

## Outcome

Sample documents receive a reasonable language tag and Shona/Ndebele content stays coherent after processing (OKR-3).

## OKRs

| ID | Measure | Baseline | Passable | Good | Excellent | How Measured | Owning Stories |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OKR-3 | Indigenous-language handling | None | One Shona or Ndebele sample coherent | Correct language tag | Both languages demoed | Sample run | TBD |

## Invariants

- **INV-1 — Local only:** The system shall perform all inference and storage on-premise with no outbound calls to external AI services.

## Done when

- Samples get English/Shona/Ndebele (or non-English) language tags.
- Indigenous sample remains coherent after processing.

## Boundaries

- Non-goal: Training language models for Shona/Ndebele.
- Waits on epic-core-local-pipeline-foundation because: pipeline and metadata language field.

## References

- parent — _bmad-output/initiative-zimsovereign-ai/initiative-zimsovereign-ai.md, CAP-4
- epic-map — docs/Epics-and-Stories (1).md, Epic 4

## Notes
