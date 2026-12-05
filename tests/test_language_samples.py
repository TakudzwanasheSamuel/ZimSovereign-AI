from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.pipeline.language import detect_language


def test_detect_shona_cues() -> None:
    text = Path("samples/sample_shona.txt").read_text(encoding="utf-8")
    assert detect_language(text) == "sn"


def test_sample_endpoint_and_list(tmp_path: Path) -> None:
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "sample.txt").write_text("Officer: Ada Lovelace\nSummary: English demo.\n", encoding="utf-8")
    (samples / "sample_shona.txt").write_text(
        Path("samples/sample_shona.txt").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    settings = Settings(
        model_path=tmp_path / "models",
        data_path=tmp_path / "data",
        output_path=tmp_path / "data" / "output",
        samples_path=samples,
        allow_external_ai=False,
    )
    client = TestClient(create_app(settings))
    listed = client.get("/v1/samples")
    assert listed.status_code == 200
    names = {row["filename"] for row in listed.json()}
    assert "sample_shona.txt" in names

    response = client.post("/v1/process/sample/sample_shona")
    assert response.status_code == 200
    body = response.json()
    assert body["language"] == "sn"
    assert "tawanda.moyo@example.gov.zw" not in body["text"]
    assert "mutauro" in body["text"].lower() or "shona" in body["text"].lower()
