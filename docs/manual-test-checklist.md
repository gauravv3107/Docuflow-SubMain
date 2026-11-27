# Manual test checklist

Use this checklist during the demo or for manual spot-checks after `scripts/run-all-tests.ps1` passes.

## Setup
- [ ] `docker compose ps` shows `cloud`, `api`, `processor` all **Up**; `bootstrap` **Exited (0)**
- [ ] `GET http://127.0.0.1:8080/healthz` returns `{"status":"ok"}`
- [ ] Open `http://127.0.0.1:8080` in a browser — redirected to `/login.html`

## Authentication
- [ ] Log in with username `demo` and the password from `.env.demo-login` — lands on Dashboard
- [ ] Open a second browser tab, navigate to `/api/documents` — returns `401`
- [ ] Log out — redirected to `/login.html`
- [ ] Attempt login 6 times with wrong password from the same IP — 6th attempt returns `429`

## Upload
- [ ] Upload `samples/generated/valid-small.pdf` — appears in list as `Received`, then `Processed` within 2 s
- [ ] Upload `samples/generated/valid-multipage.pdf` — `Processed`, page count visible on detail page
- [ ] Upload `samples/generated/notes.txt` — returns `415 Select a PDF file`
- [ ] Upload `samples/generated/oversized.pdf` (> 10 MB) — returns `413 File exceeds 10 MB`; document count unchanged
- [ ] Upload `samples/generated/empty.pdf` (0 bytes) — returns `400`

## Processing failures
- [ ] Upload `samples/generated/corrupt.pdf` — `Failed`, error code `INVALID_STRUCTURE`
- [ ] Upload `samples/generated/encrypted.pdf` — `Failed`, error code `ENCRYPTED`
- [ ] Upload `samples/generated/zero-pages.pdf` — `Failed`, error code `PAGE_COUNT`
- [ ] Upload `samples/generated/renamed-non-pdf.pdf` — `Failed`, error code `INVALID_SIGNATURE`

## Warnings
- [ ] Upload `samples/generated/js-marker.pdf` — `Processed`, `has_javascript` visible in detail page warnings
- [ ] Upload `samples/generated/embedded-marker.pdf` — `Processed`, `has_embedded_files` visible in detail page warnings

## Security
- [ ] Upload `samples/generated/valid-small.pdf` using filename `../../evil.pdf` — stored filename shows `evil.pdf`; storage key is a UUID path
- [ ] `GET /api/documents?status=INVALID` returns `400`

## Content duplicate
- [ ] Upload `samples/generated/valid-small.pdf` and then `samples/generated/content-duplicate.pdf` — second document shows `content_duplicate: true` on detail page

## Duplicate filename
- [ ] Upload `samples/generated/dup-name-first.pdf` renamed to `shared.pdf` and then `samples/generated/dup-name-second.pdf` renamed to `shared.pdf` — two independent document IDs; different page counts

## Reprocess
- [ ] On a `Failed` document, click **Reprocess** — status cycles through `Received → Validating → …` and `attempt_count` increments; prior history preserved

## Download
- [ ] Download a `Processed` document — browser saves the original file; byte count matches upload size
- [ ] Attempt to download after logout — `401`

## Delete
- [ ] Delete a `Failed` or `Processed` document — returns `204`; subsequent `GET` returns `404`
- [ ] Attempt to delete a `Validating` or `Received` document — returns `409`

## Integrations page
- [ ] Navigate to `/integrations.html` — table shows five services; Cloud Run marked **Simulated**; evidence links and last-verified date visible

## Filter and sort (Documents page)
- [ ] Filter by status `Failed` — only failed documents shown
- [ ] Search by filename fragment — matches filtered correctly
- [ ] Sort by `Size` descending — largest document first
