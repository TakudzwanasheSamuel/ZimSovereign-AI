from __future__ import annotations

import re

# Lightweight lexical cues for hackathon demos (local, no external calls).
SHONA_CUES = {
    "ndiye",
    "nekuti",
    "zvakanaka",
    "mangwanani",
    "masikati",
    "manheru",
    "tinoda",
    "vakomana",
    "vasikana",
    "nyika",
    "mutauro",
    "shona",
}
NDEBELE_CUES = {
    "yebo",
    "sawubona",
    "salani",
    "ngiyabonga",
    "kuhle",
    "umuntu",
    "abantu",
    "isindebele",
    "ndebele",
    "thina",
    "loku",
}
ENGLISH_CUES = {
    "the",
    "and",
    "officer",
    "summary",
    "ministry",
    "sample",
    "document",
    "institutional",
}


def detect_language(text: str) -> str:
    tokens = set(re.findall(r"[A-Za-z']+", text.lower()))
    if not tokens:
        return "und"
    shona = len(tokens & SHONA_CUES)
    ndebele = len(tokens & NDEBELE_CUES)
    english = len(tokens & ENGLISH_CUES)
    scores = {"sn": shona, "nd": ndebele, "en": english}
    best, score = max(scores.items(), key=lambda item: item[1])
    if score == 0:
        return "und"
    return best
