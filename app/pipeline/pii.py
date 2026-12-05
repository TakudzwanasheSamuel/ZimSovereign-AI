from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass


EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(
    r"(?:\+?263[\s-]?)?(?:0)?(?:7[1-9]|86)[\s-]?\d{3}[\s-]?\d{3,4}"
    r"|\+?\d{1,3}[\s-]?\(?\d{2,4}\)?[\s-]?\d{3}[\s-]?\d{3,4}"
)
# Zimbabwe-style national ID patterns and generic long digit IDs
ID_RE = re.compile(r"\b\d{2}-\d{6,7}[A-Z]?-\d{2}\b|\b[A-Z]?\d{6,12}[A-Z]?\b")
# Capitalized multi-word names after common labels
LABELED_PERSON_RE = re.compile(
    r"(?i)\b(?:officer|name|person|author|contact)\s*:\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)"
)
PERSON_RE = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b")
PERSON_LEAD_STOPWORDS = frozenset(
    {
        "contact",
        "hello",
        "ministry",
        "summary",
        "sample",
        "this",
        "the",
        "officer",
        "national",
        "intro",
        "table",
        "from",
    }
)


@dataclass(frozen=True)
class EntitySpan:
    entity_type: str
    start: int
    end: int
    value: str
    confidence: float
    source: str = "regex"


def detect_entities(text: str) -> list[EntitySpan]:
    """Hybrid detector: deterministic local regex rules (+ optional NER hook later)."""
    found: list[EntitySpan] = []
    found.extend(_find(text, EMAIL_RE, "EMAIL", 0.99))
    found.extend(_find(text, PHONE_RE, "PHONE", 0.95))
    found.extend(_find(text, ID_RE, "ID", 0.9))

    for match in LABELED_PERSON_RE.finditer(text):
        value = match.group(1)
        start, end = match.start(1), match.end(1)
        found.append(
            EntitySpan("PERSON", start, end, value, 0.92, source="regex-label")
        )

    # Broader person heuristic, filtered against already covered spans and emails
    covered = [(e.start, e.end) for e in found]
    for match in PERSON_RE.finditer(text):
        start, end = match.span()
        if any(start < c_end and end > c_start for c_start, c_end in covered):
            continue
        value = match.group(1)
        start, end = match.start(1), match.end(1)
        parts = value.split()
        lead = parts[0].lower()
        if lead in PERSON_LEAD_STOPWORDS:
            if len(parts) < 3:
                continue
            # Drop the stopword lead ("Contact Ada Lovelace" → "Ada Lovelace")
            value = " ".join(parts[1:])
            start = start + len(parts[0]) + 1
        if any(start < c_end and end > c_start for c_start, c_end in covered):
            continue
        if "@" in value or value.lower() in {"national id", "sample institutional"}:
            continue
        found.append(EntitySpan("PERSON", start, end, value, 0.7, source="regex-name"))
        covered.append((start, end))

    return _dedupe_overlaps(found)


def resolve_entities(entities: list[EntitySpan]) -> dict[tuple[str, str], str]:
    """Map (type, normalized value) → stable placeholder like [PERSON_1]."""
    counters: dict[str, int] = defaultdict(int)
    mapping: dict[tuple[str, str], str] = {}
    for entity in sorted(entities, key=lambda e: (e.start, -e.confidence)):
        key = (entity.entity_type, _normalize(entity.value))
        if key not in mapping:
            counters[entity.entity_type] += 1
            mapping[key] = f"[{entity.entity_type}_{counters[entity.entity_type]}]"
    return mapping


def redact_text(
    text: str, entities: list[EntitySpan], mapping: dict[tuple[str, str], str]
) -> str:
    pieces: list[str] = []
    cursor = 0
    for entity in sorted(entities, key=lambda e: e.start):
        if entity.start < cursor:
            continue
        placeholder = mapping[(entity.entity_type, _normalize(entity.value))]
        pieces.append(text[cursor : entity.start])
        pieces.append(placeholder)
        cursor = entity.end
    pieces.append(text[cursor:])
    return "".join(pieces)


def build_report(
    entities: list[EntitySpan], mapping: dict[tuple[str, str], str]
) -> dict[str, object]:
    """Operator report: types, counts, confidence only — never original values."""
    by_type: dict[str, list[float]] = defaultdict(list)
    for entity in entities:
        by_type[entity.entity_type].append(entity.confidence)

    types = []
    for entity_type, confidences in sorted(by_type.items()):
        types.append(
            {
                "entity_type": entity_type,
                "count": len(confidences),
                "unique_placeholders": len(
                    {ph for (etype, _), ph in mapping.items() if etype == entity_type}
                ),
                "avg_confidence": round(sum(confidences) / len(confidences), 3),
            }
        )
    return {
        "entity_types": types,
        "total_entities": len(entities),
        "note": "Original sensitive values are never included in this report.",
    }


def process_pii(text: str) -> tuple[str, dict[str, object]]:
    entities = detect_entities(text)
    mapping = resolve_entities(entities)
    redacted = redact_text(text, entities, mapping)
    report = build_report(entities, mapping)
    return redacted, report


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def _find(text: str, pattern: re.Pattern[str], entity_type: str, confidence: float) -> list[EntitySpan]:
    return [
        EntitySpan(entity_type, m.start(), m.end(), m.group(0), confidence)
        for m in pattern.finditer(text)
    ]


def _dedupe_overlaps(entities: list[EntitySpan]) -> list[EntitySpan]:
    ordered = sorted(entities, key=lambda e: (e.start, -(e.end - e.start), -e.confidence))
    kept: list[EntitySpan] = []
    for entity in ordered:
        if any(entity.start < k.end and entity.end > k.start for k in kept):
            continue
        kept.append(entity)
    return sorted(kept, key=lambda e: e.start)
