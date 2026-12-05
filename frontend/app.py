"""Local Streamlit demo UI for ZimSovereign AI — talks only to the local API."""

from __future__ import annotations

import json
import os

import requests
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://localhost:8000")

st.set_page_config(page_title="ZimSovereign AI", page_icon=None, layout="wide")
st.title("ZimSovereign AI")
st.caption("On-premise ingest → PII redaction → AI-ready output. No external AI APIs.")

try:
    health = requests.get(f"{API_BASE}/health", timeout=3)
    health.raise_for_status()
    st.success(f"Local API online · {health.json().get('app', 'ok')}")
except Exception as exc:
    st.error(f"Cannot reach local API at {API_BASE}. Start the backend first. ({exc})")
    st.stop()

samples = []
try:
    samples = requests.get(f"{API_BASE}/v1/samples", timeout=5).json()
except Exception:
    samples = []

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Run a demo sample")
    sample_labels = {
        f"{s['filename']} — {s['description']}": s["id"] for s in samples
    }
    choice = st.selectbox(
        "Pre-loaded samples",
        options=list(sample_labels.keys()) or ["(none found)"],
    )
    run_sample = st.button("One-click sample run", type="primary", disabled=not sample_labels)

with col_right:
    st.subheader("Or upload a document")
    uploaded = st.file_uploader(
        "PDF, DOCX, TXT, or CSV",
        type=["pdf", "docx", "txt", "csv"],
    )
    run_upload = st.button("Process upload", disabled=uploaded is None)

result = None
error = None

if run_sample and sample_labels:
    sample_id = sample_labels[choice]
    response = requests.post(
        f"{API_BASE}/v1/process/sample/{sample_id}", timeout=120
    )
    if response.ok:
        result = response.json()
    else:
        error = response.text

if run_upload and uploaded is not None:
    response = requests.post(
        f"{API_BASE}/v1/process",
        files={"file": (uploaded.name, uploaded.getvalue(), uploaded.type)},
        timeout=120,
    )
    if response.ok:
        result = response.json()
    else:
        error = response.text

if error:
    st.error(error)

if result:
    st.divider()
    st.subheader("Results")
    meta1, meta2, meta3 = st.columns(3)
    meta1.metric("File", result["filename"])
    meta2.metric("Language", result["language"])
    meta3.metric("Entities", result["redaction_report"]["total_entities"])

    st.markdown("#### Redaction report (types & counts only)")
    st.dataframe(result["redaction_report"]["entity_types"], use_container_width=True)
    st.caption(result["redaction_report"]["note"])

    st.markdown("#### Redacted text")
    st.text_area("Output", result["text"], height=260, label_visibility="collapsed")

    st.markdown("#### AI-ready JSON record")
    st.json(result["record"])
    st.download_button(
        "Download AI-ready JSON",
        data=json.dumps(result["record"], indent=2, ensure_ascii=False),
        file_name=f"{result['record'].get('download_id', 'output')}.json",
        mime="application/json",
    )
