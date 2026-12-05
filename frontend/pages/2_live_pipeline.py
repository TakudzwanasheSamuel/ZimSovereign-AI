"""Live on-premises redaction demo, then a local CAIMEX prompt preview."""

from __future__ import annotations

import html
import json
import re

import streamlit as st

from services.api_client import get_public_config, list_samples, process_sample, process_upload

_TOKEN_RE = re.compile(r"\[(?:PERSON|EMAIL|PHONE|ID)_\d+\]")
_PREFERRED_EXTENSIONS = (".pdf", ".docx", ".csv", ".txt")
_SAMPLE_MODE = "Pre-loaded Institutional Samples"
_UPLOAD_MODE = "Upload Institutional Document"
_ROUTES = (
    "CAIMEX · Schema & Policy Summarizer",
    "CAIMEX · Sector Risk & Compliance Audit",
    "CAIMEX · Sovereign Training Corpus Formatter",
)

_LANGUAGE_LABELS = {
    "en": "English (en)",
    "sn": "Shona (sn)",
    "nd": "Ndebele (nd)",
    "und": "Undetermined",
}


def _language_label(code: str | None) -> str:
    key = (code or "und").lower()
    return _LANGUAGE_LABELS.get(key, "Undetermined")


def _supported_label(config: dict) -> str:
    raw = config.get("allowed_extensions") or []
    normalized: list[str] = []
    for item in raw:
        text = str(item).strip().lower()
        if not text:
            continue
        normalized.append(text if text.startswith(".") else f".{text}")
    ordered = [ext for ext in _PREFERRED_EXTENSIONS if ext in normalized]
    ordered.extend(ext for ext in normalized if ext not in ordered)
    if not ordered:
        ordered = list(_PREFERRED_EXTENSIONS)
    return " · ".join(ext.lstrip(".").upper() for ext in ordered)


def _render_redacted(text: str) -> str:
    parts: list[str] = []
    cursor = 0
    for match in _TOKEN_RE.finditer(text):
        parts.append(html.escape(text[cursor : match.start()]))
        parts.append(f'<span class="pii-token">{html.escape(match.group(0))}</span>')
        cursor = match.end()
    parts.append(html.escape(text[cursor:]))
    body = "".join(parts).replace("\n", "<br>")
    return f'<div class="custody-sheet">{body}</div>'


def _facts(result: dict) -> dict:
    record = result.get("record") if isinstance(result.get("record"), dict) else {}
    document = record.get("document") if isinstance(record.get("document"), dict) else {}
    fields = record.get("fields") if isinstance(record.get("fields"), dict) else {}
    report = result.get("redaction_report") if isinstance(result.get("redaction_report"), dict) else {}
    entity_types = report.get("entity_types") if isinstance(report.get("entity_types"), list) else []
    return {
        "title": fields.get("title") or document.get("filename") or result.get("filename") or "Untitled record",
        "filename": result.get("filename") or document.get("filename") or "document",
        "language": _language_label(str(result.get("language") or document.get("language") or "und")),
        "lines": document.get("line_count", 0),
        "chars": document.get("char_count", 0),
        "types": [item for item in entity_types if isinstance(item, dict)],
        "total": report.get("total_entities", 0),
        "text": result.get("text") or record.get("redacted_text") or "",
        "summary": fields.get("summary_hint"),
        "ai_ready": bool(record.get("ai_ready")),
        "fmt": record.get("format") or "zimsovereign.v1",
    }


def _type_line(types: list[dict]) -> str:
    if not types:
        return "No entity classes were detected."
    return "; ".join(
        (
            f"{item.get('entity_type', 'UNKNOWN')} — "
            f"{item.get('count', 0)} detection(s), "
            f"{item.get('unique_placeholders', 0)} token(s), "
            f"avg confidence {float(item.get('avg_confidence') or 0):.0%}"
        )
        for item in types
    )


def _system_prompt(route: str, facts: dict) -> str:
    shared = (
        "You are a CAIMEX model route operating only on a zimsovereign.v1 artifact.\n"
        "The document was redacted on the institutional premises. "
        "ALLOW_EXTERNAL_AI is false at the ingestion boundary.\n"
        "Tokens such as [PERSON_1], [EMAIL_1], [PHONE_1], and [ID_1] are opaque. "
        "Do not infer, complete, or request the original values.\n"
        "Use only the sanitized record in the user message.\n\n"
    )
    if route == _ROUTES[1]:
        task = (
            "Task: sector risk and compliance audit. "
            "Assess residual disclosure risk from context around placeholders, not from hidden values.\n"
        )
    elif route == _ROUTES[2]:
        task = (
            "Task: sovereign training-corpus formatter. "
            "Propose an instruction pair that keeps every placeholder intact.\n"
        )
    else:
        task = (
            "Task: schema and policy summary. "
            "Describe the record structure and the custody rule it already satisfies.\n"
        )
    user = (
        f"Route: {route}\n"
        f"Filename: {facts['filename']}\n"
        f"Title: {facts['title']}\n"
        f"Language: {facts['language']}\n"
        f"Format: {facts['fmt']}\n"
        f"AI-ready: {facts['ai_ready']}\n"
        f"Entity inventory: {_type_line(facts['types'])}\n\n"
        "Sanitized text:\n"
        f"{facts['text']}"
    )
    return shared + task + "\n--- user message ---\n" + user


def _simulate(route: str, facts: dict) -> str:
    inventory = _type_line(facts["types"])
    header = (
        f"{route}\n"
        f"Source: {facts['filename']} · {facts['fmt']} · {facts['language']}\n"
        f"Title: {facts['title']}\n"
        f"Extent: {facts['lines']} lines, {facts['chars']} characters. "
        f"Entities stripped: {facts['total']}.\n"
        f"Inventory: {inventory}\n"
    )
    if facts["summary"]:
        header += f"Summary field: {facts['summary']}\n"
    excerpt = facts["text"].strip()
    if len(excerpt) > 700:
        excerpt = excerpt[:700].rstrip() + "…"
    if route == _ROUTES[1]:
        body = (
            "\nAudit\n"
            "The outbound artifact contains placeholders only. "
            "No email address, phone number, national ID, or personal name from the source file is present to forward.\n"
            "Residual risk is contextual: a reader may still infer an institutional setting from the surrounding prose. "
            "That risk is not a raw identifier leak.\n"
            "Control: keep ALLOW_EXTERNAL_AI false at ingestion and refuse any CAIMEX request that asks for rehydration.\n"
        )
    elif route == _ROUTES[2]:
        body = (
            "\nCorpus pair\n"
            "Instruction: Summarize this institutional record for a Zimbabwean public-interest archive. "
            "Preserve every bracketed token exactly. Do not invent the person, contact, or identifier behind it.\n"
            "Input: the sanitized text below.\n"
            "Target fields already on the artifact: title, language, line count, character count, and the redaction inventory.\n"
            "This pair is eligible for a Zimbabwe-fingerprinted corpus because the values were removed before the record left the gateway.\n"
        )
    else:
        ready = "marked ai_ready" if facts["ai_ready"] else "not marked ai_ready"
        body = (
            "\nSchema\n"
            f"The record is {facts['fmt']} and is {ready}. "
            "Stable fields are document.filename, document.language, fields.title, redacted_text, and redaction_report.\n"
            "Policy: the ingestion node did not call an external model. "
            "CAIMEX may normalize this schema for analytics only while the placeholders stay closed.\n"
        )
    return header + body + "\nSanitized excerpt\n" + excerpt


def _run(loader) -> None:
    with st.status("Local redaction pipeline", expanded=True) as status:
        status.write("Accepting the document inside the institutional perimeter.")
        status.write("Detecting language and replacing identifiers with stable placeholders.")
        try:
            result = loader()
        except RuntimeError as exc:
            status.update(label="Pipeline stopped before a record was issued", state="error")
            st.session_state["pipeline_error"] = str(exc)
            st.session_state["pipeline_result"] = None
            st.session_state["caimex_output"] = None
            return
        status.write("Writing the sanitized text as a zimsovereign.v1 record.")
        status.update(label="Redaction complete. Artifact is safe for CAIMEX.", state="complete")
    st.session_state["pipeline_result"] = result
    st.session_state["pipeline_error"] = None
    st.session_state["caimex_output"] = None
    st.session_state["caimex_route_used"] = None


for key, value in (
    ("pipeline_result", None),
    ("pipeline_error", None),
    ("caimex_output", None),
    ("caimex_route_used", None),
):
    st.session_state.setdefault(key, value)

config = get_public_config()
external = "True" if config.get("allow_external_ai") else "False"
boundary_class = "pill-terracotta" if config.get("allow_external_ai") else "pill-verified"

st.html(
    f"""
    <header class="masthead">
      <p class="kicker">Live technical demonstration</p>
      <h1 class="claude-serif pipeline-title">Sovereign Privacy Gateway &amp; CAIMEX Relay</h1>
      <div class="pill-row">
        <span class="status-pill {boundary_class}">Ingestion Boundary: ALLOW_EXTERNAL_AI = {html.escape(external)}</span>
        <span class="status-pill pill-neutral">Format: zimsovereign.v1</span>
        <span class="status-pill pill-neutral">Supported: {html.escape(_supported_label(config))}</span>
      </div>
    </header>
    """
)

st.html('<div style="height:1.5rem"></div>')
st.html('<p class="kicker">01 · Document ingestion</p>')

samples = list_samples()
sample_labels = {
    f"{item['filename']} — {item['description']}": item["id"]
    for item in samples
    if item.get("id")
}
pending_sample: str | None = None
pending_upload: tuple[str, bytes, str] | None = None

with st.container(border=True):
    mode = st.segmented_control(
        "Ingestion mode",
        options=[_SAMPLE_MODE, _UPLOAD_MODE],
        default=_SAMPLE_MODE,
        required=True,
        key="ingest_mode",
        label_visibility="collapsed",
        width="stretch",
    )
    if mode == _UPLOAD_MODE:
        uploaded = st.file_uploader(
            "Institutional document",
            type=["pdf", "docx", "txt", "csv"],
            key="institution_upload",
        )
        if st.button(
            "Sanitize & Structure Document",
            type="primary",
            disabled=uploaded is None,
            width="stretch",
            key="run_upload",
        ) and uploaded is not None:
            pending_upload = (
                uploaded.name,
                uploaded.getvalue(),
                uploaded.type or "application/octet-stream",
            )
    else:
        choice = st.selectbox(
            "Pre-loaded samples",
            options=list(sample_labels) or ["No samples returned by the local node"],
            disabled=not sample_labels,
            key="sample_choice",
        )
        if not sample_labels:
            st.caption("Start the local API to load the institutional samples, or switch to upload.")
        if (
            st.button(
                "Run Sovereign Redaction Pipeline",
                type="primary",
                disabled=not sample_labels,
                width="stretch",
                key="run_sample",
            )
            and choice in sample_labels
        ):
            pending_sample = sample_labels[choice]

just_ran = pending_sample is not None or pending_upload is not None
if pending_sample is not None:
    sample_id = pending_sample
    _run(lambda: process_sample(sample_id))
elif pending_upload is not None:
    upload_name, upload_bytes, upload_mime = pending_upload
    _run(lambda: process_upload(upload_name, upload_bytes, upload_mime))

if st.session_state["pipeline_error"]:
    st.error(st.session_state["pipeline_error"])

result = st.session_state["pipeline_result"]
if not isinstance(result, dict):
    with st.container(border=True, height=148):
        st.html(
            """
            <p class="empty-copy">Run a pre-loaded institutional sample or upload a PDF, DOCX, CSV, or TXT file. The gateway detects language, strips identifiers, and returns a zimsovereign.v1 record. No external model is called at ingestion.</p>
            """
        )
    st.stop()

facts = _facts(result)
report = result.get("redaction_report") if isinstance(result.get("redaction_report"), dict) else {}
entity_rows = []
for item in facts["types"]:
    entity_rows.append(
        {
            "Entity Type": str(item.get("entity_type", "")),
            "Detections": int(item.get("count") or 0),
            "Unique Tokens": int(item.get("unique_placeholders") or 0),
            "Avg Confidence": float(item.get("avg_confidence") or 0) * 100,
        }
    )

st.html('<div style="height:1.5rem"></div>')
st.html('<p class="kicker">02 · Execution trace and redaction audit</p>')

if not just_ran:
    with st.status(
        "Redaction complete. Artifact is safe for CAIMEX.",
        state="complete",
        expanded=False,
    ):
        st.write("Document accepted inside the institutional perimeter.")
        st.write(f"Language tagged as {facts['language']}.")
        st.write(f"{facts['total']} identifier span(s) replaced with stable placeholders.")
        st.write("zimsovereign.v1 record retained for the CAIMEX preview on this page.")

document, language, stripped, payload = st.columns(4, gap="medium")
document.metric("Document", str(facts["filename"]))
language.metric("Detected Language", facts["language"])
stripped.metric("PII Entities Stripped", f"{int(facts['total'])}")
payload.metric("Payload Status", "AI-Ready · Zero Raw PII")

st.dataframe(
    entity_rows,
    hide_index=True,
    column_config={
        "Entity Type": st.column_config.TextColumn("Entity Type"),
        "Detections": st.column_config.NumberColumn("Detections", format="%d"),
        "Unique Tokens": st.column_config.NumberColumn("Unique Tokens", format="%d"),
        "Avg Confidence": st.column_config.ProgressColumn(
            "Avg Confidence",
            min_value=0,
            max_value=100,
            format="%.0f%%",
            color="#D97757",
        ),
    },
)
if report.get("note"):
    st.caption(str(report["note"]))

st.html('<div style="height:1.5rem"></div>')
st.html('<p class="kicker">03 · Custody boundary</p>')

sanitized, artifact = st.columns(2, gap="large", vertical_alignment="top")
with sanitized:
    st.html('<h2 class="panel-label">Sanitized Institutional Text · Safe for CAIMEX</h2>')
    st.html(_render_redacted(str(facts["text"])))
with artifact:
    record = result.get("record") if isinstance(result.get("record"), dict) else {}
    download_id = str(record.get("download_id") or "output")
    with st.container(border=True):
        st.html('<div class="artifact-bar">zimsovereign.v1 · JSON Payload</div>')
        st.download_button(
            "Download AI-ready JSON",
            data=json.dumps(record, indent=2, ensure_ascii=False),
            file_name=f"{download_id}.json",
            mime="application/json",
            type="secondary",
            width="stretch",
            key="download_record",
        )
        st.json(record, expanded=2)

st.html('<div style="height:1.5rem"></div>')
st.html('<p class="kicker">04 · Downstream CAIMEX preview</p>')

with st.container(border=True):
    st.html(
        """
        <h2 class="panel-label">How this record is offered to CAIMEX</h2>
        <p class="empty-copy">The route below is a local preview. It reads the sanitized artifact already produced on this node. The ingestion boundary stays closed.</p>
        """
    )
    route = st.segmented_control(
        "CAIMEX model route",
        options=list(_ROUTES),
        default=_ROUTES[0],
        required=True,
        key="caimex_route",
        width="stretch",
    )
    with st.expander("Inspect Outbound CAIMEX System Prompt & Zero-PII Payload", expanded=False):
        st.code(_system_prompt(str(route), facts), language="text")
    if st.button(
        "Simulate CAIMEX Inference on Sanitized Artifact",
        type="primary",
        width="stretch",
        key="simulate_caimex",
    ):
        st.session_state["caimex_output"] = _simulate(str(route), facts)
        st.session_state["caimex_route_used"] = str(route)

    output = st.session_state.get("caimex_output")
    used = st.session_state.get("caimex_route_used")
    if output:
        note = f"Local simulation · {used}" if used else "Local simulation"
        st.html(f'<p class="kicker">{html.escape(note)}</p>')
        st.html(f'<div class="custody-sheet prose-sheet">{html.escape(str(output))}</div>')
    else:
        st.html(
            """
            <div class="custody-sheet prose-sheet"><p class="empty-copy">The simulation appears here after you run it. It cites only the title, language, entity inventory, and redacted text from the artifact above.</p></div>
            """
        )
