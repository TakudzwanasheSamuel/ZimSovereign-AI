# Architecture
## ZimSovereign AI
**Version:** 1.0  
**Date:** 2026-12-05  
**Status:** Draft  
**Method:** BMAD (`bmad-create-architecture`)  
**Note:** Existing BMAD agent characters used as defined; no redefinition.

### 1. High-Level Architecture
```
[Web UI / API] → [FastAPI Orchestrator] → [Local Pipeline]
                                      ↓
                    [Document Loader] → [Language Detector]
                                      ↓
                    [Hybrid PII Detector] → [Entity Resolver]
                                      ↓
                    [Redactor (typed placeholders)] → [Optional Safe Summary]
                                      ↓
                    [Cleaner / Structurer] → [Output Formatter]
                                      ↓
                    [Local Storage / Download] + [Audit Log]
```
All components run inside the institution’s environment. Models are loaded from local disk (Hugging Face format or CAIMEX-hosted). No external AI API calls.

### 2. Technology Stack

**Backend**
- **API & Orchestration:** Python + FastAPI
- **Local Models:** Hugging Face Transformers / PyTorch (quantized where possible); CAIMEX for hosting/serving if available
- **Document Handling:** PyMuPDF / python-docx / unstructured (or equivalent local libraries)
- **PII Detection:** Hybrid — regex rules + local NER (spaCy, GLiNER, or HF model) + optional small LLM
- **Redaction:** Typed stable placeholders with coreference consistency
- **Language:** FastText or local language-ID model; optional lightweight adapters for Shona/Ndebele
- **Storage:** Local filesystem or SQLite for metadata/audit (no external DB required)
- **Packaging:** Docker + Docker Compose

**Frontend (Demo UI)**
- Streamlit (recommended for hackathon speed) **or** simple React/HTML/JS served by FastAPI
- Responsibilities: file upload, sample selection, progress display, redaction report view, before/after comparison (no original sensitive data), download of AI-ready output
- Runs entirely locally; talks only to the local FastAPI backend

### 3. Frontend & Backend Responsibilities

**Backend (FastAPI)**
- Accept uploads and sample requests
- Run the full local pipeline (load → language → hybrid PII detection → resolve → redact → clean → structure)
- Return structured JSON + redaction report
- Serve downloadable files
- Enforce no external calls

**Frontend (Demo UI)**
- Provide a simple browser interface for judges and operators
- Allow upload or selection of pre-loaded samples
- Display processing status, redaction report (types/counts only), and download links
- Optionally show a side-by-side or highlighted view of redacted output
- Remain fully local and lightweight

### 4. Data Flow
1. User uploads document or selects demo sample via the frontend.
2. Frontend sends the request to the FastAPI backend.
3. Loader extracts raw text.
4. Language detector tags content.
5. Hybrid PII detector (regex + local NER + optional small LLM) identifies entities with confidence scores and spans.
6. Entity resolver ensures coreference stability (same value → same placeholder).
7. Redactor replaces entities with typed stable placeholders (`[PERSON_1]`, `[EMAIL_1]`, etc.).
8. Optional: local LLM generates a short safe summary that preserves relationships.
9. Cleaner normalizes text, extracts key fields, and produces structured JSON.
10. Output is saved locally and offered for download; redaction report (types + counts only) is shown in the frontend.
11. All steps logged locally.

### 4. Key Design Decisions
- **Strict locality:** Model loading and inference never call external endpoints. Configuration enforces local paths only.
- **Context-aware redaction:** Hybrid detection + typed stable placeholders with coreference consistency so downstream AI still sees structure and relationships.
- **Modular pipeline:** Each stage (load, detect, resolve, redact, structure) is a separate function/module so pieces can be swapped or improved independently.
- **Demo-first packaging:** One-command start + pre-loaded samples so judges can try it immediately.
- **Fallback layers:** Rule-based PII patterns sit alongside model detection for reliability on modest hardware.
- **Optional fluency modes:** Support for type-preserving pseudonyms or a short safe summary when higher naturalness is needed.

### 5. Deployment Topology (On-Premise)
- Single Docker Compose stack containing:
  - FastAPI app
  - Model volume (mounted local models)
  - Optional CAIMEX service if the environment provides it
- Minimum recommended: 16 GB RAM, multi-core CPU (GPU optional but helpful).
- Configuration via environment variables or `.env` file (model paths, PII rules, output directory).

### 6. Security & Privacy Controls
- No data egress.
- Redaction report never shows original sensitive values.
- Optional encrypted local mapping file for reversible redaction (kept on-premises only).
- Input validation and file-type restrictions on upload.

### 7. Extensibility
- New languages: add detector + optional normalizer.
- New entity types: extend PII rules and model prompts/config.
- Output formats: add exporters (JSONL, Parquet, RAG chunks, embeddings).
- Future: batch processing, scheduled jobs, simple local RAG demo on the cleaned output.

### 8. Risks & Mitigations
- Model size / speed → Use quantized models; document hardware requirements; provide CPU fallback.
- Accuracy on local languages → Start with detection + basic handling; show examples; allow rule overrides.
- Demo reliability → Pre-load working samples; include a “sample run” button; clear error messages.

### 9. Context-Aware PII Redaction Design
**Recommended baseline (hackathon scope):**
- **Hybrid Detector**: Regex for structured items (emails, phones, IDs) + local NER (spaCy, GLiNER, or HF model) + optional small local LLM for ambiguous cases.
- **Entity Resolver**: Maps identical values to the same placeholder ID across the document.
- **Redactor**: Replaces spans with typed placeholders while preserving surrounding text.
- **Report**: Returns only entity type, count, and average confidence.

**Optional extensions:**
- Type-preserving pseudonyms generated by a local small model or faker-style rules.
- Short safe summary that describes relationships without values.
- Encrypted local mapping file for reversible use cases (never leaves the premises).

This design keeps all processing on-premise and maximises utility of the resulting dataset.

### 10. Next Steps
Approve architecture → create Epics & Stories → implement core pipeline and demo → push to GitHub → update Devpost submission.
