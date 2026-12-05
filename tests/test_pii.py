from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.pipeline.pii import detect_entities, process_pii, resolve_entities


SAMPLE = Path("samples/sample.txt").read_text(encoding="utf-8")


def test_detect_core_pii_types() -> None:
    entities = detect_entities(SAMPLE)
    types = {e.entity_type for e in entities}
    assert {"EMAIL", "PHONE", "ID", "PERSON"} <= types
    assert all(e.confidence > 0 for e in entities)


def test_coreference_stable_placeholders() -> None:
    text = "Contact Ada Lovelace at ada@example.com. Ada Lovelace also uses ada@example.com."
    entities = detect_entities(text)
    mapping = resolve_entities(entities)
    redacted, report = process_pii(text)
    assert redacted.count("[PERSON_1]") >= 2
    assert redacted.count("[EMAIL_1]") >= 2
    assert "ada@example.com" not in redacted
    assert "Ada Lovelace" not in redacted
    report_blob = str(report)
    assert "ada@example.com" not in report_blob
    assert "Ada Lovelace" not in report_blob
    assert report["total_entities"] >= 2
    assert mapping[("EMAIL", "ada@example.com")] == "[EMAIL_1]"


def test_process_endpoint_redacts_sample(tmp_path: Path) -> None:
    settings = Settings(
        model_path=tmp_path / "models",
        data_path=tmp_path / "data",
        output_path=tmp_path / "data" / "output",
        samples_path=tmp_path / "samples",
        allow_external_ai=False,
    )
    client = TestClient(create_app(settings))
    response = client.post(
        "/v1/process",
        files={"file": ("sample.txt", SAMPLE.encode("utf-8"), "text/plain")},
    )
    assert response.status_code == 200
    body = response.json()
    assert "tawanda.moyo@example.gov.zw" not in body["text"]
    assert "+263 77 123 4567" not in body["text"]
    assert "63-458921-A-12" not in body["text"]
    assert "[EMAIL_" in body["text"]
    assert "[PHONE_" in body["text"]
    assert "[ID_" in body["text"]
    report = body["redaction_report"]
    assert report["total_entities"] >= 3
    assert "tawanda" not in str(report).lower()
    assert all("entity_type" in row for row in report["entity_types"])
    assert body["record"]["format"] == "zimsovereign.v1"
