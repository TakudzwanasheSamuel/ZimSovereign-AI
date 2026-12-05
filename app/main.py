from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from app.config import Settings, get_settings
from app.pipeline.language import detect_language
from app.pipeline.loader import UnsupportedFileTypeError, extract_text, normalize_extension
from app.pipeline.pii import process_pii
from app.pipeline.structure import clean_text, structure_record
from app.schemas import ProcessResponse, SampleInfo


SAMPLE_DESCRIPTIONS = {
    "sample.txt": "English institutional sample with PII",
    "sample_shona.txt": "Shona sample with local-language cues and PII",
}


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    if settings.allow_external_ai:
        raise RuntimeError(
            "External AI is disabled for sovereignty. Set ALLOW_EXTERNAL_AI=false."
        )

    settings.output_path.mkdir(parents=True, exist_ok=True)
    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.state.settings = settings

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "app": settings.app_name}

    @app.get("/config/public")
    def public_config() -> dict[str, object]:
        """Expose non-secret local path configuration for operators."""
        return {
            "model_path": str(settings.model_path),
            "data_path": str(settings.data_path),
            "output_path": str(settings.output_path),
            "samples_path": str(settings.samples_path),
            "allow_external_ai": settings.allow_external_ai,
            "allowed_extensions": sorted(settings.allowed_extensions),
        }

    @app.get("/v1/samples", response_model=list[SampleInfo])
    def list_samples() -> list[SampleInfo]:
        samples_dir = Path(settings.samples_path)
        if not samples_dir.exists():
            return []
        items: list[SampleInfo] = []
        for path in sorted(samples_dir.glob("*")):
            if path.suffix.lower() not in settings.allowed_extensions:
                continue
            items.append(
                SampleInfo(
                    id=path.stem,
                    filename=path.name,
                    description=SAMPLE_DESCRIPTIONS.get(
                        path.name, "Pre-loaded demo sample"
                    ),
                )
            )
        return items

    @app.post("/v1/process", response_model=ProcessResponse)
    async def process_document(file: UploadFile = File(...)) -> ProcessResponse:
        filename = file.filename or "upload"
        content = await file.read()
        return _process_bytes(filename, content, file.content_type, settings)

    @app.post("/v1/process/sample/{sample_id}", response_model=ProcessResponse)
    def process_sample(sample_id: str) -> ProcessResponse:
        samples_dir = Path(settings.samples_path)
        matches = list(samples_dir.glob(f"{sample_id}.*"))
        if not matches:
            raise HTTPException(status_code=404, detail=f"Sample '{sample_id}' not found")
        path = matches[0]
        return _process_bytes(path.name, path.read_bytes(), None, settings)

    @app.get("/v1/download/{job_id}")
    def download_record(job_id: str) -> JSONResponse:
        path = Path(settings.output_path) / f"{job_id}.json"
        if not path.exists():
            raise HTTPException(status_code=404, detail="Output not found")
        return JSONResponse(content=json.loads(path.read_text(encoding="utf-8")))

    @app.exception_handler(RuntimeError)
    async def runtime_error_handler(_request, exc: RuntimeError) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    return app


def _process_bytes(
    filename: str,
    content: bytes,
    content_type: str | None,
    settings: Settings,
) -> ProcessResponse:
    extension = normalize_extension(filename)
    if extension not in settings.allowed_extensions:
        allowed = ", ".join(sorted(settings.allowed_extensions))
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{extension or '(none)'}'. Allowed types: {allowed}",
        )

    try:
        text = extract_text(filename, content)
    except UnsupportedFileTypeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to extract text from '{filename}': {exc}",
        ) from exc

    language = detect_language(text)
    redacted_text, report = process_pii(text)
    cleaned = clean_text(redacted_text)
    record = structure_record(
        filename=filename,
        language=language,
        redacted_text=cleaned,
        redaction_report=report,
    )

    job_id = Path(filename).stem
    out_path = Path(settings.output_path) / f"{job_id}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    record["download_id"] = job_id

    return ProcessResponse(
        filename=filename,
        language=language,
        text=cleaned,
        content_type=content_type,
        redaction_report=report,
        record=record,
    )


app = create_app()
