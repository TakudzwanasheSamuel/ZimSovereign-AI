# Product Requirements Document (PRD)
## ZimSovereign AI
**Version:** 1.0  
**Date:** 2026-12-05  
**Status:** Draft (Hackathon-focused)  
**Method:** BMAD (`bmad-prd`)  
**Hackathon:** Econet E-Novate Hackathon 2026  
**Note:** Existing BMAD agent characters used as defined; no redefinition.

### 1. Overview
ZimSovereign AI is an on-premise intelligent data infrastructure platform that converts raw institutional records and indigenous-language content into secure, structured, AI-ready datasets. All processing (including PII detection/redaction and structuring) runs on locally hosted models. No data leaves the institution’s environment and no external AI APIs are used.

Primary goal for the hackathon: deliver a clear, working end-to-end demo plus a clean GitHub repository that judges can review.

### 2. Problem Statement
Zimbabwean institutions hold large volumes of useful records and local-language knowledge, but most of it is unstructured and contains sensitive information. Sending it to external AI platforms creates privacy, security, and data-sovereignty risks. At the same time, the lack of high-quality local datasets limits the development of AI systems that understand Zimbabwean context.

### 3. Goals
- Provide a reliable local pipeline: ingest → detect/redact PII → clean/structure → produce AI-ready output.
- Preserve enough context after redaction that the resulting dataset remains useful for training or RAG.
- Support indigenous-language content (at minimum Shona and Ndebele detection + basic handling).
- Run entirely on local models (CAIMEX / Hugging Face / PyTorch stack).
- Deliver a judge-friendly demo and public (or access-granted) GitHub repo.

### 4. Non-Goals (Hackathon Scope)
- Full production multi-tenant SaaS.
- Training new foundation models from scratch.
- Real-time streaming of millions of documents.
- Cloud deployment or external API calls for inference.

### 5. Users
- **Primary:** Data/IT staff at Zimbabwean institutions (government, education, NGOs, enterprises) who need to prepare internal data for local AI use.
- **Secondary:** Judges evaluating the hackathon submission.
- **Tertiary:** Researchers or developers building Zimbabwe-focused local models.

### 6. Functional Requirements
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-1 | Accept document uploads (PDF, DOCX, TXT, CSV) via **web frontend UI** or API | Must |
| FR-2 | Detect PII entities (names, IDs, phones, emails, addresses, dates of birth, etc.) using a hybrid local approach (regex rules + local NER + optional small LLM) | Must |
| FR-3 | Redact PII using typed stable placeholders (`[PERSON_1]`, `[EMAIL_1]`, etc.) that preserve surrounding context, relationships, and coreference across the document | Must |
| FR-4 | Clean and structure unstructured text into consistent JSON / structured records | Must |
| FR-5 | Detect language and apply basic handling for Shona and Ndebele content | Should |
| FR-6 | Produce downloadable AI-ready output (JSON/CSV + optional embeddings or RAG-ready chunks) | Must |
| FR-7 | Show operator a clear redaction report (entity types, counts, confidence) in the **frontend UI** with no original sensitive values exposed | Should |
| FR-8 | Simple local deployment (Docker Compose or equivalent) that starts both backend and frontend | Must |
| FR-9 | Demo mode with pre-loaded sample documents accessible from the **frontend** | Must |
| FR-10 | Audit log of processing steps (local only) | Could |
| FR-11 | Optional mode for type-preserving pseudonyms or a short safe summary that preserves relationships | Could |
| FR-12 | Provide a simple local **frontend UI** for upload, sample selection, progress, report view, and download | Must |

### 7. Non-Functional Requirements
- **Privacy / Sovereignty:** All inference and storage stay on-premise. No outbound calls to external AI services.
- **Performance:** Process a typical 5–10 page institutional document in under 60 seconds on modest local hardware.
- **Usability:** A non-expert can run the demo and understand the output in under 5 minutes.
- **Security:** No secrets in code; local model paths and PII rules configurable.
- **Demo readiness:** Public demo URL (or clear instructions) + GitHub repo with README and sample data.

### 8. Success Metrics (Hackathon)
- End-to-end demo works on a sample institutional-style document.
- PII is correctly redacted while context remains readable.
- At least one indigenous-language example is handled.
- GitHub repo is clean, runnable, and linked in the Devpost submission.
- Judges can understand the value of data sovereignty in under 3 minutes.

### 9. Risks & Mitigations
- Local model accuracy on PII or local languages → Hybrid detection (rules + NER + optional LLM) + confidence scores and rule overrides.
- Context loss after redaction → Typed stable placeholders with coreference consistency + optional safe summary.
- Hardware constraints → Optimize for CPU-friendly or quantized models; provide clear system requirements.
- Time pressure → Focus on one polished pipeline path (hybrid detection + typed placeholders) rather than many features.

### 11. Context-Aware PII Redaction Approach
The system uses a hybrid, fully local strategy:
1. **Detection**: Regex patterns for structured PII + local NER model + optional small LLM for context-sensitive cases.
2. **Redaction**: Typed stable placeholders that remain consistent across the document (same entity → same placeholder).
3. **Preservation**: Surrounding text and relationships stay intact so the output remains useful for AI.
4. **Reporting**: Operator sees only types, counts, and confidence — never original values.
5. **Optional**: Type-preserving pseudonyms or a short safe summary for higher fluency.

### 10. Next Steps
Approve this PRD → Architecture → Epics & Stories → implement on demo hardware → update Devpost with GitHub and demo URL.
