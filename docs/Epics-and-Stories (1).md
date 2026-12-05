# Epics and Stories
## ZimSovereign AI
**Version:** 1.0  
**Date:** 2026-12-05  
**Status:** Draft  
**Method:** BMAD (`bmad-create-epics-and-stories`)  
**Inputs:** `PRD.md`, `Architecture.md`  
**Note:** Existing BMAD agent characters used as defined; no redefinition.

### Epic 1: Core Local Pipeline Foundation
**Goal:** Stand up the basic FastAPI service that can load a document, run local processing, and return structured output.

**Stories:**
1. **Project Scaffold & Local Config**  
   As a developer, I need a clean Python project with FastAPI, local model path configuration, and Docker Compose so the stack starts with one command.  
   **Acceptance:** `docker compose up` brings up the service; config loads model paths from environment; README explains setup.

2. **Document Loader**  
   As a system, I need to extract text from PDF, DOCX, and TXT uploads (or local samples).  
   **Acceptance:** Supported file types return clean text; unsupported types return a clear error.

3. **Basic Output Formatter**  
   As a system, I need to return structured JSON containing cleaned text and metadata.  
   **Acceptance:** Endpoint returns valid JSON with original filename, language tag (placeholder ok), and processed text.

### Epic 2: PII Detection & Context-Preserving Redaction
**Goal:** Reliably detect sensitive entities with a hybrid local approach and replace them using typed stable placeholders that keep context and relationships useful.

**Stories:**
1. **Hybrid Local PII Detector**  
   As a system, I need a hybrid detector (regex rules for structured PII + local NER model + optional small LLM) that finds common PII types with confidence scores and spans.  
   **Acceptance:** On sample documents, names, emails, phone numbers, and IDs are detected; results include entity type, span, and confidence.

2. **Entity Resolver for Coreference**  
   As a system, I need identical values across the document to map to the same placeholder ID so relationships stay consistent.  
   **Acceptance:** The same person or email appearing multiple times receives the same placeholder (e.g., `[PERSON_1]`).

3. **Typed Placeholder Redaction**  
   As a system, I need to replace detected entities with typed stable placeholders (`[PERSON_1]`, `[EMAIL_1]`, etc.) while keeping surrounding text intact.  
   **Acceptance:** Redacted text is readable; relationships are still understandable; original sensitive values do not appear in the output.

4. **Redaction Report**  
   As an operator, I need a summary of what was redacted (counts by type, confidence) without seeing the original values.  
   **Acceptance:** UI or API returns a report showing entity types and counts only.

5. **Optional Safe Summary (Could)**  
   As a system, I can optionally generate a short safe summary that describes relationships without exposing values.  
   **Acceptance:** Summary is generated locally and clearly marked as optional.

### Epic 3: Cleaning, Structuring & AI-Ready Output
**Goal:** Turn the redacted text into consistent, downloadable, AI-ready datasets.

**Stories:**
1. **Text Cleaner & Normalizer**  
   As a system, I need basic cleaning (whitespace, encoding, simple formatting) after redaction.  
   **Acceptance:** Output text is consistent and free of obvious artifacts.

2. **Structured Record Generator**  
   As a system, I need to produce JSON records with key fields extracted or marked.  
   **Acceptance:** Downloadable JSON contains structured fields plus full redacted text.

3. **Demo Samples & One-Click Run**  
   As a judge or user, I need pre-loaded sample documents (including at least one indigenous-language example) and a button/endpoint to process them.  
   **Acceptance:** Sample run completes and shows before/after or redacted output.

### Epic 4: Language Handling & Indigenous Content
**Goal:** Make the pipeline aware of local languages so Zimbabwean content is not treated as noise.

**Stories:**
1. **Language Detection**  
   As a system, I need to detect English, Shona, and Ndebele (or at least flag non-English).  
   **Acceptance:** Sample documents receive a correct or reasonable language tag.

2. **Basic Indigenous Handling**  
   As a system, I need the cleaner and redactor to preserve local terms rather than dropping or corrupting them.  
   **Acceptance:** Shona/Ndebele sample remains coherent after processing.

### Epic 5: Frontend Demo UI, Packaging & Submission Readiness
**Goal:** Deliver a clear local frontend for judges plus easy packaging and submission.

**Stories:**
1. **Simple Web Demo Frontend**  
   As a judge or operator, I need a clean local frontend (Streamlit or lightweight HTML/JS) to upload or select a sample, see progress, view the redaction report, and download results.  
   **Acceptance:** Frontend works in a browser against the local backend; results are clear; no sensitive data is shown; sample run is one click.

2. **Backend API Endpoints for Frontend**  
   As a system, I need stable FastAPI endpoints that the frontend can call for upload, sample processing, status, report, and download.  
   **Acceptance:** Frontend successfully drives the full pipeline through the API; responses match the documented schema.

3. **Docker Packaging & README**  
   As a developer or judge, I need clear instructions and a one-command local start that brings up both backend and frontend.  
   **Acceptance:** README covers prerequisites, setup, sample run, and hardware notes; Docker Compose starts the full stack.

4. **GitHub & Devpost Update**  
   As a team, I need the repo pushed (public or with judge access) and the Devpost submission updated with the GitHub link and demo URL.  
   **Acceptance:** Devpost fields are filled; judges can access the code and try the demo.

### Suggested Implementation Order
1. Epic 1 (scaffold + loader + basic API)  
2. Epic 2 (PII + redaction)  
3. Epic 3 (structuring + samples)  
4. Epic 5 (UI + packaging) in parallel with Epic 4  
5. Final polish and Devpost update

### Next BMAD Steps
- Review and approve these epics & stories.
- Begin implementation (start with Epic 1).
- Optionally generate detailed story files with `bmad-create-story` for the first stories.

---
*Created with BMAD `bmad-create-epics-and-stories`. Agent characters remain as defined in the skills.*
