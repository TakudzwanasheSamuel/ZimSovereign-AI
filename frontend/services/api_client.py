"""Typed client for the local ZimSovereign FastAPI process."""

from __future__ import annotations

import os
from urllib.parse import quote

import requests

API_BASE = os.getenv("API_BASE", "http://localhost:8000")

_DEFAULT_PUBLIC_CONFIG: dict = {
    "model_path": "./models",
    "data_path": "./data",
    "output_path": "./data/output",
    "samples_path": "./samples",
    "allow_external_ai": False,
    "allowed_extensions": [".csv", ".docx", ".pdf", ".txt"],
}


def check_health() -> dict | None:
    """Return the /health payload, or None when the local node is unreachable."""
    try:
        response = requests.get(f"{API_BASE}/health", timeout=3)
        response.raise_for_status()
        body = response.json()
    except (requests.RequestException, ValueError):
        return None
    return body if isinstance(body, dict) else None


def get_public_config() -> dict:
    """Return /config/public, falling back to local defaults if the node is down."""
    try:
        response = requests.get(f"{API_BASE}/config/public", timeout=5)
        response.raise_for_status()
        body = response.json()
    except (requests.RequestException, ValueError):
        return dict(_DEFAULT_PUBLIC_CONFIG)
    if not isinstance(body, dict):
        return dict(_DEFAULT_PUBLIC_CONFIG)
    return {**_DEFAULT_PUBLIC_CONFIG, **body}


def list_samples() -> list[dict]:
    """Return demo samples as [{id, filename, description}, ...]."""
    try:
        response = requests.get(f"{API_BASE}/v1/samples", timeout=5)
        response.raise_for_status()
        body = response.json()
    except (requests.RequestException, ValueError):
        return []
    if not isinstance(body, list):
        return []
    samples: list[dict] = []
    for item in body:
        if not isinstance(item, dict):
            continue
        samples.append(
            {
                "id": str(item.get("id", "")),
                "filename": str(item.get("filename", "")),
                "description": str(item.get("description", "")),
            }
        )
    return samples


def process_sample(sample_id: str) -> dict:
    """Run a pre-loaded sample and return the process payload."""
    safe_id = quote(sample_id, safe="")
    response = _post(f"{API_BASE}/v1/process/sample/{safe_id}")
    return response.json()


def process_upload(filename: str, file_bytes: bytes, mime_type: str) -> dict:
    """Upload a document and return the process payload."""
    response = _post(
        f"{API_BASE}/v1/process",
        files={"file": (filename, file_bytes, mime_type or "application/octet-stream")},
    )
    return response.json()


def _post(url: str, **kwargs: object) -> requests.Response:
    try:
        response = requests.post(url, timeout=120, **kwargs)
    except requests.RequestException as exc:
        raise RuntimeError(f"Cannot reach the local API at {API_BASE}.") from exc
    if not response.ok:
        raise RuntimeError(_detail_message(response))
    return response


def _detail_message(response: requests.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        text = response.text.strip()
        return text or f"Request failed ({response.status_code})"
    detail = payload.get("detail") if isinstance(payload, dict) else None
    if isinstance(detail, str) and detail.strip():
        return detail
    if isinstance(detail, list):
        parts: list[str] = []
        for item in detail:
            if isinstance(item, dict) and item.get("msg"):
                parts.append(str(item["msg"]))
            else:
                parts.append(str(item))
        if parts:
            return "; ".join(parts)
    return f"Request failed ({response.status_code})"
