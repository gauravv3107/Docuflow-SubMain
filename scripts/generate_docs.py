"""Generate all DOCX deliverables for the DocuFlow college project.
Run from the repository root with the .venv active:
    .venv\\Scripts\\python.exe scripts/generate_docs.py
"""
import sys
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = Path("design")
OUT.mkdir(exist_ok=True)


# ───────────────────────────────────────────────
# helpers
# ───────────────────────────────────────────────

def new_doc(title: str, subtitle: str = "") -> Document:
    doc = Document()
    s = doc.styles["Normal"]
    s.font.name = "Calibri"
    s.font.size = Pt(11)
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)
    h = doc.add_heading(title, 0)
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if subtitle:
        p = doc.add_paragraph(subtitle)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].font.size = Pt(12)
    doc.add_paragraph("DocuFlow — Cloud Computing College Project")
    doc.add_paragraph("27 November 2026")
    doc.add_page_break()
    return doc


def h1(doc, text):  return doc.add_heading(text, 1)
def h2(doc, text):  return doc.add_heading(text, 2)
def h3(doc, text):  return doc.add_heading(text, 3)
def para(doc, text): return doc.add_paragraph(text)
def code(doc, text):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.name = "Courier New"
    r.font.size = Pt(9)
    return p

def table(doc, headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    hrow = t.rows[0]
    for i, h in enumerate(headers):
        c = hrow.cells[i]
        c.text = h
        c.paragraphs[0].runs[0].bold = True
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            t.rows[ri + 1].cells[ci].text = str(val)
    return t


# ───────────────────────────────────────────────
# 1. Cloud Project / Security Assessment Report
# ───────────────────────────────────────────────

def build_report():
    doc = new_doc("DocuFlow — Cloud Project & Security Assessment Report")
    h1(doc, "1. Executive Summary")
    para(doc, "DocuFlow Lite is a college cloud-computing project that traces a synthetic PDF "
         "from upload through validation to its final processing result. The system demonstrates "
         "four Google Cloud services (Cloud Storage, Firestore, Eventarc, Cloud Logging) emulated "
         "locally via Floci GCP, with a Flask API backend and a separate processing worker. "
         "All eight automated test cases (T01–T08) plus six additional security tests pass "
         "against the live Docker Compose stack.")

    h1(doc, "2. Architecture")
    h2(doc, "2.1 Services")
    table(doc,
        ["Component", "Technology", "Role"],
        [
            ["Flask API", "Python 3.13 / Gunicorn", "Authentication, upload, download, metadata queries"],
            ["PDF Processor", "Python 3.13 / Gunicorn", "Deep validation, state transitions, duplicate detection"],
            ["Cloud Storage (Floci)", "floci/floci-gcp 0.13.0", "Private object store for PDF bytes"],
            ["Firestore (Floci)", "floci/floci-gcp 0.13.0", "Document metadata, history, idempotency, audit"],
            ["Eventarc (Floci)", "floci/floci-gcp 0.13.0", "Object-finalized trigger → processor HTTP endpoint"],
            ["Cloud Logging (Floci)", "floci/floci-gcp 0.13.0", "Structured log ingestion and retrieval"],
            ["Frontend", "HTML / CSS / vanilla JS", "Same-origin SPA served by the Flask API"],
        ]
    )
    h2(doc, "2.2 Document lifecycle states")
    para(doc, "Received → Validating → Validated → Processed  |  Failed (from any active stage)")
    para(doc, "Every state transition is committed in a Firestore transaction conditioned on "
         "current_attempt_id and expected prior state, preventing concurrent or stale updates.")

    h1(doc, "3. Security Assessment")
    h2(doc, "3.1 Authentication")
    table(doc,
        ["Control", "Mechanism"],
        [
            ["Session token", "secrets.token_urlsafe(32) cookie, httponly, SameSite=Strict"],
            ["CSRF", "Per-session token; every mutation requires X-CSRF-Token header"],
            ["Login rate limit", ">5 failures/min per IP → 429 before credential check"],
            ["Upload rate limit", ">10/min per session → 429"],
            ["Password storage", "bcrypt + per-password salt; length capped at 72 bytes"],
            ["Session expiry", "Sliding idle timeout (default 30 min)"],
        ]
    )
    h2(doc, "3.2 Input validation")
    table(doc,
        ["Check", "Outcome"],
        [
            ["MIME type ≠ application/pdf", "HTTP 415"],
            ["Extension ≠ .pdf", "HTTP 415"],
            ["Size > 10 MiB (streaming)", "HTTP 413; no storage write"],
            ["Size = 0 bytes", "HTTP 400"],
            ["Path-traversal filename", "Sanitised to basename; opaque UUID storage key"],
            ["Bad status query param", "HTTP 400"],
        ]
    )
    h2(doc, "3.3 Content inspection (processor)")
    table(doc,
        ["Check", "Error code"],
        [
            ["Missing %PDF- signature", "INVALID_SIGNATURE"],
            ["Corrupt structure", "INVALID_STRUCTURE"],
            ["Encrypted PDF", "ENCRYPTED"],
            ["Zero or >5000 pages", "PAGE_COUNT"],
            ["XRef object count > 50 000", "OBJECT_LIMIT"],
            ["JavaScript actions", "has_javascript (warning, not failure)"],
            ["Embedded files", "has_embedded_files (warning, not failure)"],
        ]
    )
    h2(doc, "3.4 Response headers")
    para(doc, "Every response carries: Content-Security-Policy (default-src 'self'; frame-ancestors 'none'; "
         "object-src 'none'), X-Content-Type-Options: nosniff, X-Frame-Options: DENY, "
         "Referrer-Policy: no-referrer, Cache-Control: no-store.")
    h2(doc, "3.5 Known limitations")
    para(doc, "• Single demo user; no multi-tenancy or OAuth.\n"
         "• Session store is SQLite (/tmp); not shared across replicas.\n"
         "• Cloud Run processor is Simulated via Compose (Docker socket unavailable inside Floci).\n"
         "• No TLS between containers in local Compose environment.")

    h1(doc, "4. Integration Verification")
    table(doc,
        ["Service", "Status", "Evidence"],
        [
            ["Cloud Storage", "Native", "SDK CRUD + anonymous 403 — sdk-probe.txt"],
            ["Eventarc", "Native", "Object-finalized delivered to processor — event-trace.json"],
            ["Firestore", "Native", "Transactions and history — sdk-probe.txt"],
            ["Cloud Logging", "Native", "38+ structured entries written and listed — logging.txt"],
            ["Cloud Run", "Simulated", "CONDITION_FAILED (missing Docker socket) — cloud-run.json"],
        ]
    )

    h1(doc, "5. Test Results")
    table(doc,
        ["Test", "Description", "Result"],
        [
            ["Unauthorized", "Unauthenticated list → 401", "Passed"],
            ["CSRF", "Missing token → 403", "Passed"],
            ["T01", "Valid upload — full state cycle Received→Processed", "Passed"],
            ["T02", "Wrong MIME/extension → 415", "Passed"],
            ["Empty file", "0-byte upload → 400", "Passed"],
            ["T03", "Oversized → 413; no metadata change", "Passed"],
            ["T04", "Same event redelivered — idempotent", "Passed"],
            ["corrupt", "INVALID_STRUCTURE failure code", "Passed"],
            ["encrypted", "ENCRYPTED failure code", "Passed"],
            ["zero", "PAGE_COUNT failure code", "Passed"],
            ["signature", "INVALID_SIGNATURE failure code", "Passed"],
            ["T06", "Detail endpoint returns Processed", "Passed"],
            ["Download", "Byte-identical + nosniff header", "Passed"],
            ["Reprocess", "New attempt, history preserved", "Passed"],
            ["Duplicate content", "content_duplicate flag + independent ID", "Passed"],
            ["Delete", "204 then 404", "Passed"],
            ["JS and embedded warnings", "Both warning flags set", "Passed"],
            ["Path traversal", "Filename sanitised; UUID storage key", "Passed"],
            ["Duplicate filename", "Independent IDs and storage keys", "Passed"],
            ["Query filter validation", "Valid filter works; invalid status → 400", "Passed"],
            ["Upload rate limit", "11th upload in 60 s → 429", "Passed"],
            ["Login rate limit", "6th attempt from same IP → 429", "Passed"],
            ["T05", "Forced worker failure → CONTROLLED_FAILURE", "Passed"],
            ["T07", "22 log entries; allowlist + sentinel clean", "Passed"],
            ["T08", "5 integration claims linked; Cloud Run Simulated", "Passed"],
        ]
    )
    doc.save(OUT / "DocuFlow-Assessment-Report.docx")
    print("Generated DocuFlow-Assessment-Report.docx")


# ───────────────────────────────────────────────
# 2. Setup and Operations Guide
# ───────────────────────────────────────────────

def build_setup_guide():
    doc = new_doc("DocuFlow — Setup and Operations Guide")
    h1(doc, "Prerequisites")
    table(doc, ["Tool", "Version", "Purpose"], [
        ["Docker Desktop", "4.x", "Container runtime with WSL2 backend"],
        ["Floci CLI", "1.0.0", "GCP emulator management"],
        ["Python", "3.13+", "Virtual environment and test runner"],
        ["Git", "2.50+", "Source control"],
        ["PowerShell", "5.1+", "Helper scripts"],
    ])

    h1(doc, "First-time setup")
    code(doc, "git clone <repo-url> Docuflow-main\ncd Docuflow-main\ngit config core.hooksPath .githooks\npowershell -ExecutionPolicy Bypass -File scripts\\setup.ps1")
    para(doc, "setup.ps1 builds the Docker image, generates a fresh bcrypt demo password, writes .env, "
         "and starts the full Compose stack. The printed password must be saved — it will not be shown again.")

    h1(doc, "Starting and stopping")
    code(doc, "docker compose up -d          # start all services\ndocker compose down           # stop and remove containers\ndocker compose ps             # check service health")

    h1(doc, "Running the test suite")
    code(doc, "powershell -ExecutionPolicy Bypass -File scripts\\run-all-tests.ps1")
    para(doc, "This installs requirements into .venv, runs unit tests, then verify.py (T01–T08 + security), then finish.py (T05/T07/T08).")

    h1(doc, "Resetting the demo")
    code(doc, "powershell -ExecutionPolicy Bypass -File scripts\\reset-demo.ps1")
    para(doc, "Clears all Firestore documents and GCS objects without restarting containers.")

    h1(doc, "Loading demo fixtures")
    code(doc, "powershell -ExecutionPolicy Bypass -File scripts\\load-demo-scenario.ps1")
    para(doc, "Generates synthetic samples and uploads five documents: valid, multipage, content duplicate, JS-marker, and corrupt.")

    h1(doc, "Accessing the application")
    table(doc, ["URL", "Description"], [
        ["http://127.0.0.1:8080", "Login page"],
        ["http://127.0.0.1:8080/index.html", "Dashboard"],
        ["http://127.0.0.1:8080/upload.html", "Upload PDFs"],
        ["http://127.0.0.1:8080/documents.html", "Document list with filter/sort"],
        ["http://127.0.0.1:8080/integrations.html", "Integration status"],
    ])
    para(doc, "Username: demo   Password: contents of .env.demo-login")

    h1(doc, "Troubleshooting")
    table(doc, ["Symptom", "Resolution"], [
        ["bootstrap exits non-zero", "Run docker compose logs bootstrap; check cloud container is healthy first"],
        ["Login returns 500", "Check DEMO_PASSWORD_HASH is set in .env and the api container has restarted with the new value"],
        ["verify.py fails T01", "Ensure processor container is up and Eventarc trigger was registered (check bootstrap logs)"],
        ["Floci not reachable", "Run floci gcp status and floci gcp doctor; ensure Docker Desktop is running"],
    ])
    doc.save(OUT / "DocuFlow-Setup-Guide.docx")
    print("Generated DocuFlow-Setup-Guide.docx")


# ───────────────────────────────────────────────
# 3. Demo Plan (7-10 min)
# ───────────────────────────────────────────────

def build_demo_plan():
    doc = new_doc("DocuFlow — 7-Minute Demo Plan")
    h1(doc, "Overview")
    para(doc, "This script guides a live 7–10 minute demonstration of the DocuFlow system against a running Docker Compose stack.")
    table(doc, ["Segment", "Duration", "What to show"], [
        ["Introduction", "1 min", "Open compose.yaml in VS Code. Explain 4 services: cloud (Floci), processor, api, and frontend."],
        ["Authentication", "1 min", "Open browser at http://127.0.0.1:8080. Show redirect to login. Log in with demo credentials. Point out CSRF token in DevTools Network tab."],
        ["Happy path upload", "1.5 min", "Upload valid-small.pdf. Watch Dashboard counts update live. Open document detail. Show Received→Validating→Validated→Processed history timeline."],
        ["Rejection cases", "1.5 min", "Upload notes.txt (415). Upload oversized.pdf (413). Upload corrupt.pdf — wait for INVALID_STRUCTURE failure code. Upload encrypted.pdf — ENCRYPTED."],
        ["Security features", "1 min", "Upload js-marker.pdf — show has_javascript warning. Try uploading ../../evil.pdf — show sanitised filename. Show Login tab rate-limiting (attempt 6× bad password)."],
        ["Integrations page", "0.5 min", "Open /integrations.html. Walk through Cloud Storage/Firestore/Eventarc/Logging Native vs Cloud Run Simulated."],
        ["Evidence", "1 min", "Open evidence/after/matrix.md — all 25 checks passed. Open evidence/after/redacted.jsonl — structured logs with no sensitive data. Open evidence/integration-status.json."],
        ["Wrap-up", "0.5 min", "Summarise: 4 GCP services, end-to-end event flow, 25 automated tests, full documentation set."],
    ])
    h1(doc, "Pre-demo checklist")
    para(doc, "☐  docker compose ps — all services Up\n"
         "☐  .env.demo-login present\n"
         "☐  powershell scripts\\load-demo-scenario.ps1 run (documents pre-loaded)\n"
         "☐  Browser at http://127.0.0.1:8080\n"
         "☐  VS Code open with compose.yaml, backend/app.py, processor/app.py visible\n"
         "☐  evidence/ folder open in Explorer")
    doc.save(OUT / "DocuFlow-Demo-Plan.docx")
    print("Generated DocuFlow-Demo-Plan.docx")


# ───────────────────────────────────────────────
# 4. Topic Guides (19 concepts)
# ───────────────────────────────────────────────

TOPICS = [
    ("Cloud Storage", "Object store for private PDF bytes. Buckets hold blobs addressed by generation-locked keys.",
     "SDK CRUD: create bucket, upload blob, download, list, delete. IAM enforced: anonymous REST download returns 403.",
     "storage_client().bucket(BUCKET).blob(key).upload_from_file(stream, if_generation_match=0)"),
    ("Firestore", "Document database. Documents grouped in collections; subcollections for history.",
     "CRUD, transactions (firestore.transactional), batch writes, ordered queries.",
     "db.collection('documents').document(fid).get().to_dict()"),
    ("Eventarc", "Event delivery from Cloud Storage object-finalized to processor HTTP endpoint.",
     "Trigger registered via bootstrap.py. CloudEvents 1.0 envelope: id, source, type, time, data.",
     "POST /events with ce-type: google.cloud.storage.object.v1.finalized"),
    ("Cloud Logging", "Structured JSON log ingestion and retrieval.",
     "v2/entries:write to ingest; v2/entries:list to retrieve. Field allowlist enforced by T07.",
     "print(json.dumps({...}), flush=True)"),
    ("Cloud Run", "Serverless container runtime (Simulated via Compose in this project).",
     "CONDITION_FAILED returned when Docker socket is unavailable inside Floci. Processor runs as Compose service.",
     "evidence/setup/cloud-run.json"),
    ("IAM", "Identity and Access Management. Floci enforces IAM for GCS REST and token generation.",
     "FLOCI_GCP_SERVICES_IAM_AUTHORIZATION_MODE=enforce. Bootstrap admin: api@docuflow.iam.gserviceaccount.com.",
     "POST /v1/projects/-/serviceAccounts/{account}:generateAccessToken"),
    ("Flask API", "Python micro-framework for REST endpoints and same-origin frontend serving.",
     "Blueprint, before_request, errorhandler, after_request. Gunicorn multi-threaded worker.",
     "app.register_blueprint(routes)"),
    ("Gunicorn", "Python WSGI server. API uses gthread workers; processor uses sync.",
     "gunicorn --bind 0.0.0.0:8080 --threads 4 backend.app:create_app()",
     "compose.yaml command entries"),
    ("bcrypt", "Adaptive password hashing with per-password salt.",
     "hashpw at setup; checkpw at login. Length capped at 72 bytes (bcrypt limit).",
     "bcrypt.checkpw(password.encode(), hash.encode())"),
    ("CSRF protection", "Synchroniser Token Pattern. Per-session token returned on /api/auth/me.",
     "Every mutation requires X-CSRF-Token header; compared with hmac.compare_digest.",
     "hmac.compare_digest(session[0], request.headers.get('X-CSRF-Token',''))"),
    ("Session management", "SQLite-backed sessions with sliding idle expiry.",
     "httponly SameSite=Strict cookie. Rate limiting stored in hits table.",
     "connection().execute('SELECT csrf,actor FROM sessions WHERE id=? AND expires>?', ...)"),
    ("pypdf", "Pure-Python PDF parser. Used for signature check, structure parse, page count, warning detection.",
     "PdfReader(strict=True). Traverses XRef for /JavaScript, /EmbeddedFile objects.",
     "pdf = PdfReader(io.BytesIO(data), strict=True)"),
    ("Idempotency", "Prevents duplicate state transitions from redelivered Eventarc events.",
     "idempotency/{attempt_id} document. advance() transaction conditioned on current_attempt_id.",
     "claim.set({'event_id': event_id, 'outcome': 'Validating'})"),
    ("CloudEvents", "CNCF open standard for event metadata. 1.0 envelope used by Eventarc.",
     "id (ce-id), source, type (ce-type), time, data fields. No filename or bytes in envelope.",
     "request.headers.get('ce-type') == 'google.cloud.storage.object.v1.finalized'"),
    ("Docker Compose", "Multi-container orchestration for local development.",
     "YAML anchors (&app, <<: *app) reduce repetition. depends_on with condition: service_completed_successfully.",
     "compose.yaml services: cloud, bootstrap, processor, api"),
    ("Floci GCP", "Local GCP emulator suite. 25 services. IAM enforcement mode.",
     "floci gcp start/stop/status/services/doctor/env. Compose image: floci/floci-gcp.",
     "floci gcp status → version 0.13.0, edition community"),
    ("Rate limiting", "Sliding-window per-IP login limit and per-session upload limit in SQLite.",
     "DELETE expired hits before counting. INSERT only after count check passes.",
     "rate_check('login:'+remote_addr, limit, record=False) before credential check"),
    ("Content Security Policy", "HTTP header preventing XSS and injection attacks.",
     "default-src 'self'; frame-ancestors 'none'; object-src 'none'. Applied to every response.",
     "@app.after_request def headers(response): response.headers.update({...})"),
    ("Audit logging", "Content-free audit trail in Firestore.",
     "audit/{entry_id}: action, actor, file_id (nullable), UTC timestamp. Delete retains audit record.",
     "db.collection('audit').document(uuid4().hex).set({...})"),
]

def build_topic_guides():
    doc = new_doc("DocuFlow — Concept and Topic Guides")
    h1(doc, "Introduction")
    para(doc, "This guide explains the 19 key concepts and technologies used in DocuFlow. "
         "Each section includes what the concept is, how it is used in this project, "
         "and a code excerpt or configuration reference.")

    for i, (name, what, how, snippet) in enumerate(TOPICS, 1):
        h2(doc, f"{i}. {name}")
        h3(doc, "What it is")
        para(doc, what)
        h3(doc, "How DocuFlow uses it")
        para(doc, how)
        h3(doc, "Reference")
        code(doc, snippet)

    doc.save(OUT / "DocuFlow-Topic-Guides.docx")
    print("Generated DocuFlow-Topic-Guides.docx")


# ───────────────────────────────────────────────
# 5. Role Walkthroughs (5 roles)
# ───────────────────────────────────────────────

WALKTHROUGHS = [
    ("Student Uploader", [
        ("Sign in", "Open http://127.0.0.1:8080. Enter username 'demo' and your password. The system returns a session cookie and a CSRF token.", "What happens if I enter the wrong password 6 times?", "Your IP is rate-limited for 60 seconds (HTTP 429). This prevents brute-force attacks."),
        ("Upload a PDF", "Click Upload. Select or drag a PDF ≤ 10 MB with a .pdf extension. The progress bar fills as bytes are streamed.", "Can I upload a Word document?", "No. The API checks the MIME type (application/pdf) and the file extension. Anything else returns HTTP 415."),
        ("Track processing", "Return to the Dashboard or Documents page. Status updates every 2.5 seconds. Received → Validating → Validated → Processed.", "What does 'Failed' mean?", "The PDF failed deep validation. The error code (e.g. INVALID_STRUCTURE, ENCRYPTED) explains why. You can click Reprocess to try again."),
        ("Download", "Open the document detail page. Click Download. The browser saves the original file — byte-identical to what you uploaded.", "Is my file secure?", "Bytes are stored in a private GCS bucket. Only authenticated API requests can download them. No anonymous access."),
    ]),
    ("Assessor / Marker", [
        ("Verify test evidence", "Open evidence/after/matrix.md. Each line shows a check name, Passed/Failed, and the actual observed value.", "How do I know the tests ran against the live stack?", "The event-trace.json file captures the actual file_id, GCS generation number, and processing history timestamps from the running containers."),
        ("Check integration claims", "Open evidence/integration-status.json (or the /integrations.html page). Five services listed with Native or Simulated status and links to supporting evidence.", "Why is Cloud Run Simulated?", "The Floci emulator requires a Docker socket inside the container to deploy Cloud Run jobs. That socket is unavailable in the Compose network. The processor runs as a Compose service instead, which is disclosed and evidenced."),
        ("Review structured logs", "Open evidence/after/redacted.jsonl. Each line is a JSON object. Field names are limited to the allowlist. No filenames, PDF bytes, or credentials appear.", "How is the log scanner enforced?", "tests/finish.py T07 applies a regex sentinel check and raises an assertion error if any disallowed field or sensitive pattern is found."),
        ("Read the report", "Open design/DocuFlow-Assessment-Report.docx. Section 5 contains the full test results table with 25 checks.", "Can I reproduce the test run?", "Yes — run: powershell -ExecutionPolicy Bypass -File scripts\\run-all-tests.ps1 with Docker Desktop running."),
    ]),
    ("Security Reviewer", [
        ("Review authentication flow", "backend/app.py lines 61-82: rate_check is called before bcrypt.checkpw. A rate-limited IP receives 429 without the server performing any password work.", "Could an attacker enumerate valid usernames?", "The 401 response is identical whether the username or password is wrong. No timing difference is observable because bcrypt is not called after the rate limit fires."),
        ("Review input validation", "backend/app.py upload handler: MIME and extension checked before reading bytes. Bytes are counted during streaming; limit abort happens before any storage call.", "What about malformed Content-Length?", "The app never trusts Content-Length alone. It counts actual bytes read from the stream."),
        ("Review content inspection", "processor/app.py inspect_pdf: signature check on raw bytes, then PdfReader(strict=True). JavaScript and embedded-file detection traverses the full object tree including trailer and indirect references.", "Are JavaScript payloads executed?", "No. The parser reads object structure only. Bytes are never rendered, scripts never evaluated, attachments never extracted."),
        ("Review log hygiene", "infra/cloud.py log(): item dict is constructed with an explicit field set. No **kwargs passthrough. T07 enforces the allowlist post-run.", "Is the demo password ever logged?", "No. tests/finish.py checks that the plaintext password from .env.demo-login does not appear anywhere in the container log output."),
        ("Review credential hygiene", ".githooks/pre-commit runs scripts/scan-staged.py on every commit. It detects private keys, AWS tokens, GitHub PATs, and plaintext DEMO_PASSWORD_HASH= in staged changes.", "What if I accidentally add credentials to a file?", "The commit is blocked and you are shown the pattern that matched. Inspect and unstage the file before retrying."),
    ]),
    ("Developer", [
        ("Understand the data model", "Read docs/metadata-schema.md. The documents/{file_id} record has 22 fields. Nullable result fields (sha256, page_count, warnings) are written only by the processor.", "Why are file_id and storage_key separate?", "file_id is the stable document identifier. storage_key is an opaque uploads/{uuid}/{uuid}.pdf path. Separating them prevents enumeration of storage objects from document IDs."),
        ("Trace an event", "1. API creates Firestore document with status=Received and uploads blob.\n2. Floci Eventarc fires google.cloud.storage.object.v1.finalized to http://processor:8080/events.\n3. Processor validates ce-type, bucket, and key pattern.\n4. advance() transaction: Received→Validating.\n5. Download bytes, inspect_pdf(), advance: Validating→Validated→Processed.", "What happens if the processor crashes mid-flight?", "The document stays in Validating. Manual reprocessing via POST /api/documents/{fid}/reprocess resets it to Received with a new attempt_id, preserving all prior history."),
        ("Add a new API endpoint", "1. Add a @routes.get or @routes.post decorated function in backend/app.py.\n2. Add authentication via the protect() before_request guard (already applied to all /api/ paths).\n3. Add a test in tests/verify.py.\n4. Update docs/api.md.", "How is the CSRF guard applied?", "protect() runs before every request. It checks the session cookie and, for non-GET/HEAD/OPTIONS methods, compares X-CSRF-Token with the session's stored CSRF token using hmac.compare_digest."),
        ("Run only unit tests offline", "No Docker or network required:\n.venv\\Scripts\\python.exe -m unittest discover -s tests -p 'test_*.py'", "What do the unit tests cover?", "test_parser.py: 7 offline PDF inspection cases. test_state_and_api.py: 4 Firestore transaction guard cases (forward-only state, stale attempt rejection)."),
    ]),
    ("Cloud Architect", [
        ("Understand the emulation boundary", "Floci GCP 0.13.0 emulates 25 GCP services locally. IAM authorization is enforced (FLOCI_GCP_SERVICES_IAM_AUTHORIZATION_MODE=enforce). Token generation, GCS IAM, Firestore transactions, Eventarc delivery, and Cloud Logging write/list are all verified natively.", "What would change for a real GCP deployment?", "Remove EmulatorCredentials from infra/cloud.py. Set EMULATOR_URL to the real GCP endpoint. Use Workload Identity for authentication. Deploy the processor image to Cloud Run. Register the Eventarc trigger against the real bucket."),
        ("Review the event contract", "Read docs/event-contract.md. The CloudEvents 1.0 envelope carries id, source, type (google.cloud.storage.object.v1.finalized), time, and data (bucket, name, generation). No filename, PDF bytes, or credentials travel in the envelope.", "How is replay distinguished from a new event?", "The processor checks the idempotency/{attempt_id} record. A second delivery of the same ce-id finds the state already advanced past Received and returns without effect (HTTP 204)."),
        ("Understand the IAM flow", "bootstrap.py calls POST /v1/projects/-/serviceAccounts/api@docuflow.iam.gserviceaccount.com:generateAccessToken to obtain a short-lived token. EmulatorCredentials.refresh() is called transparently by the GCP SDK when the token expires.", "Why not use Application Default Credentials?", "ADC requires a real GCP project or a service account JSON key. The emulator token endpoint replicates the IAM token API, allowing the standard SDK to work without real credentials."),
        ("Identify extension paths", "See docs/extension-points.md. Key paths: multi-user OAuth, real Cloud Run deployment, Eventarc real delivery, server-side pagination, persistent session store, signed URL downloads, and Cloud Monitoring metrics.", "Is the current architecture horizontally scalable?", "The API is stateless except for the SQLite session store. Replacing SQLite with Firestore or Redis would allow multiple API replicas. The processor is stateless and can scale independently via Cloud Run."),
    ]),
]

def build_walkthroughs():
    doc = new_doc("DocuFlow — Role Walkthroughs and Q&A")
    h1(doc, "Introduction")
    para(doc, "This guide provides step-by-step walkthroughs for five roles, each with anticipated questions and answers.")
    for role, steps in WALKTHROUGHS:
        h1(doc, role)
        for i, item in enumerate(steps, 1):
            if len(item) == 4:
                step, action, q, a = item
            else:
                step, action = item[0], item[1]; q = a = None
            h2(doc, f"Step {i}: {step}")
            para(doc, action)
            if q:
                h3(doc, f"Q: {q}")
                para(doc, f"A: {a}")
    doc.save(OUT / "DocuFlow-Role-Walkthroughs.docx")
    print("Generated DocuFlow-Role-Walkthroughs.docx")


# ───────────────────────────────────────────────
# Entry point
# ───────────────────────────────────────────────

if __name__ == "__main__":
    build_report()
    build_setup_guide()
    build_demo_plan()
    build_topic_guides()
    build_walkthroughs()
    print("All DOCX files written to", OUT.resolve())
