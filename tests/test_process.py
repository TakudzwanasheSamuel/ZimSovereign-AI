import io
from pathlib import Path

from docx import Document
from fastapi.testclient import TestClient
import pymupdf

from app.config import Settings, get_settings
from app.main import create_app


def make_client(tmp_path: Path) -> TestClient:
    settings = Settings(
        model_path=tmp_path / "models",
        data_path=tmp_path / "data",
        output_path=tmp_path / "data" / "output",
        samples_path=tmp_path / "samples",
        allow_external_ai=False,
    )
    return TestClient(create_app(settings))


def _docx_bytes(paragraph: str, table_cell: str) -> bytes:
    document = Document()
    document.add_paragraph(paragraph)
    table = document.add_table(rows=1, cols=1)
    table.cell(0, 0).text = table_cell
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def _pdf_bytes(text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    payload = doc.tobytes()
    doc.close()
    return payload


def test_health(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_public_config_exposes_local_paths(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.get("/config/public")
    body = response.json()
    assert response.status_code == 200
    assert body["allow_external_ai"] is False
    assert ".txt" in body["allowed_extensions"]
    assert str(tmp_path / "models") in body["model_path"]


def test_process_txt_returns_structured_json(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    content = b"Hello from Harare institutional archive."
    response = client.post(
        "/v1/process",
        files={"file": ("sample.txt", content, "text/plain")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["filename"] == "sample.txt"
    assert body["language"] in {"en", "und"}
    assert "Harare" in body["text"]
    assert body["record"]["ai_ready"] is True


def test_process_csv_returns_text(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    content = b"name,role\nAda,Analyst\n"
    response = client.post(
        "/v1/process",
        files={"file": ("people.csv", content, "text/csv")},
    )
    assert response.status_code == 200
    assert "Ada" in response.json()["text"]


def test_process_pdf_returns_text(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.post(
        "/v1/process",
        files={"file": ("note.pdf", _pdf_bytes("Bulawayo archive note"), "application/pdf")},
    )
    assert response.status_code == 200
    assert "Bulawayo" in response.json()["text"]


def test_process_docx_includes_table_text(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    payload = _docx_bytes("Intro paragraph", "Table secret value")
    response = client.post(
        "/v1/process",
        files={
            "file": (
                "memo.docx",
                payload,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert response.status_code == 200
    text = response.json()["text"]
    assert "Intro paragraph" in text
    assert "Table secret value" in text


def test_corrupt_pdf_returns_client_error(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.post(
        "/v1/process",
        files={"file": ("broken.pdf", b"not-a-pdf", "application/pdf")},
    )
    assert response.status_code == 400
    assert "Unable to extract text" in response.json()["detail"]


def test_settings_load_from_environment(monkeypatch, tmp_path: Path) -> None:
    get_settings.cache_clear()
    monkeypatch.setenv("MODEL_PATH", str(tmp_path / "env-models"))
    monkeypatch.setenv("DATA_PATH", str(tmp_path / "env-data"))
    monkeypatch.setenv("ALLOW_EXTERNAL_AI", "false")
    settings = Settings()
    assert settings.model_path == tmp_path / "env-models"
    assert settings.data_path == tmp_path / "env-data"
    get_settings.cache_clear()


def test_unsupported_type_rejected(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    response = client.post(
        "/v1/process",
        files={"file": ("malware.exe", b"MZ", "application/octet-stream")},
    )
    assert response.status_code == 400
    detail = response.json()["detail"]
    assert "Unsupported file type" in detail
    assert ".pdf" in detail
    assert ".txt" in detail


def test_external_ai_flag_blocks_app_boot(tmp_path: Path) -> None:
    settings = Settings(
        model_path=tmp_path / "models",
        data_path=tmp_path / "data",
        output_path=tmp_path / "data" / "output",
        samples_path=tmp_path / "samples",
        allow_external_ai=True,
    )
    try:
        create_app(settings)
        assert False, "expected RuntimeError"
    except RuntimeError as exc:
        assert "External AI is disabled" in str(exc)
