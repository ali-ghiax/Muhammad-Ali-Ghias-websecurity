# SENTINEL – Web Security Assurance Platform

Authorized educational laboratory for a university web-security competition (Visio Spark).

**Hard scope:** fictional accounts, synthetic data, and **localhost only** (`127.0.0.1`).  
Do **not** deploy publicly. Do **not** use real credentials.

Passing V1–V5 demonstrates these laboratory controls in the local environment only. It does **not** mean either portal is production-secure.

---

## Project overview

SENTINEL provides:

1. A **Learning Edition** employee portal (`SENTINEL/vulnerable_app/`) with five instructor-facing educational weaknesses.
2. An independent **Secured Edition** portal (`SENTINEL/fixed_app/`) with matching UX and remediations.
3. A **Security Assurance** dashboard (`SENTINEL/pentest_tool/`) that runs five regression modules, stores evidence, compares before/after phases, and exports reports.

Portals share routes and visual design but use **separate databases** and **separate session cookies**. Only one portal may bind port **5000** at a time. The dashboard stays on port **5001**.

Windows one-click starters live in `Application Run/`. Screenshots are under `Pictures/`.

---

## Architecture

```
Browser
  ├─ http://127.0.0.1:5000  →  SENTINEL/vulnerable_app OR fixed_app  (SQLite users.db)
  └─ http://127.0.0.1:5001  →  SENTINEL/pentest_tool                 (SQLite security_results.db)
                                    │
                                    └─ bounded Requests client → 127.0.0.1:5000 only
```

| Component | Path | Bind | Database |
|---|---|---|---|
| Learning portal | `SENTINEL/vulnerable_app/` | `127.0.0.1:5000` | `SENTINEL/vulnerable_app/users.db` |
| Secured portal | `SENTINEL/fixed_app/` | `127.0.0.1:5000` | `SENTINEL/fixed_app/users.db` |
| Assessment console | `SENTINEL/pentest_tool/` | `127.0.0.1:5001` | `SENTINEL/pentest_tool/security_results.db` |
| Evidence tree | `SENTINEL/evidence/` | — | Markdown placeholders, screenshots/, reports/ |

Supporting docs (under `SENTINEL/`): `LAB_CASES.md`, `REMEDIATION.md`, `FINAL_AUDIT.md`, `MANUAL_VERIFICATION_CHECKLIST.md`.

---

## Technology stack

- Python 3.11+ (tested on 3.12)
- Flask 3, Jinja2, Werkzeug
- SQLite3
- Requests (console → portal)
- Pytest
- HTML5 / CSS3 / vanilla JavaScript (custom design system; no CDN UI frameworks required)

---

## Installation

### Windows (PowerShell)

```powershell
cd SENTINEL
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Linux / macOS

```bash
cd SENTINEL
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Optional: copy `.env.example` to `.env` to set `FIXED_APP_SECRET`, `VULNERABLE_APP_SECRET`, or `PENTEST_TOOL_SECRET`. If unset, secrets are generated under `instance/` on first run.

---

## Database initialization and reset

```powershell
# Windows (from SENTINEL/)
cd vulnerable_app
..\.venv\Scripts\python.exe seed.py --reset
cd ..\fixed_app
..\.venv\Scripts\python.exe seed.py --reset
cd ..
.\reset_database.bat   # optional wrapper for both portal DBs
```

```bash
# Linux / macOS (from SENTINEL/)
cd vulnerable_app && ../.venv/bin/python seed.py --reset && cd ..
cd fixed_app && ../.venv/bin/python seed.py --reset && cd ..
```

Show seeded accounts (from inside a portal directory):

```powershell
python seed.py --show-credentials
```

Portal reset does **not** delete `SENTINEL/pentest_tool/security_results.db` (assessment history). To clear evidence history, stop the console and delete that file, then restart.

---

## Dummy (fictional) accounts

| ID | Username | Password | Role | Profile marker |
|---|---|---|---|---|
| 1 | `nashwan` | `GhiasLab#2026` | employee | `SENTINEL-PROFILE-MARKER:NASHWAN-001` |
| 2 | `Bishu` | `BishuLab#2026` | employee | `SENTINEL-PROFILE-MARKER:BISHU-002` |
| 3 | `administrator` | `AdminLab#2026` | admin | `SENTINEL-PROFILE-MARKER:ADMIN-003` |

Identity markers:

- Authenticated dashboard: `SENTINEL-AUTHENTICATED-USER`
- Admin page: `SENTINEL-ADMIN-ACCESS-GRANTED`
- Version: `SENTINEL-PORTAL-VERSION:learning` / `:secured`

---

## Startup commands and ports

| Service | Port | Command (from `SENTINEL/`) |
|---|---|---|
| Learning portal | 5000 | `cd vulnerable_app` → `python app.py` |
| Secured portal | 5000 | `cd fixed_app` → `python app.py` |
| Assurance console | 5001 | `cd pentest_tool` → `python app.py` |

Windows helpers (`SENTINEL/` or `Application Run/`):

```powershell
.\start_portal.bat    # choose Learning (1) or Secured (2)
.\start_tool.bat      # console on 5001
```

**Rule:** stop the process on 5000 before switching editions. Keep the console running on 5001.

### Employee portal routes (both editions)

| Route | Purpose | Lab case |
|---|---|---|
| `/` | Redirect to login or dashboard | — |
| `/login` | Standard sign-in | V1 |
| `/quick-login` | Independent alternate sign-in | V2 |
| `/dashboard` | Employee home + auth marker | — |
| `/admin` | Administration directory | V3 |
| `/profile/<id>` | Profile detail | V4 |
| `/search` | Employee search | V5 |
| `/logout` | POST sign-out | — |

Also: `/lab-cases`, `/health`, `/ready`, `/about`, `/security-information`.

---

## Assessment workflow

1. Start **Learning** portal on `:5000` and console on `:5001`.
2. Open http://127.0.0.1:5001/settings → set phase to **Before remediation**.
3. Open **Security Test Modules** → run V1–V5 individually or **Run All**.
4. Review History, Evidence Centre, and Finding Details.
5. Stop Learning portal. Start **Secured** portal on `:5000`.
6. Set phase to **After remediation**. Re-run V1–V5.
7. Open **Before/After Comparison** and **Reports**.

Modules (independent):

| ID | Name | Route |
|---|---|---|
| V1 | SQL Query Safety | `POST /login` |
| V2 | Authentication Validation | `POST /quick-login` |
| V3 | Role Authorization | `GET /admin` |
| V4 | Profile Access Control | `GET /profile/<id>` |
| V5 | Output Escaping | `GET /search` |

### Documented local test fixtures

- V1 optional fixture accounts (organizer-approved): `nashwan`, `Bishu`, `administrator` (module detail form).
- V5 harmless markup marker: `<span data-sentinel="lab">marker</span>` plus manual browser verification field.
- No attack payload libraries; inputs stay within the fictional lab.

### Before / after procedure

1. Phase = `before_remediation` while Learning portal is on `:5000`.
2. Capture results (and optional screenshots under `evidence/screenshots/`).
3. Switch to Secured portal on `:5000`.
4. Phase = `after_remediation`; re-run modules.
5. Comparison remediation % uses **valid recorded pairs only** (never invents missing runs).

---

## Evidence collection

- Automatic sanitized response excerpts on every module run.
- Finding Details: screenshot path (`evidence/screenshots/...`), Network-tab reference, manual notes.
- Secrets (passwords, cookies, keys) are redacted before storage/display.
- Evidence is rendered as escaped inert text in the console.

Do not fabricate screenshots or findings. Leave placeholders empty until a real local capture exists.

---

## Report export

From http://127.0.0.1:5001/reports :

- **Export CSV** → `evidence/reports/sentinel_results_*.csv`
- **Export JSON summary** → `evidence/reports/sentinel_assessment_*.json`
- **Export full HTML report** → `evidence/reports/sentinel_report_SUMMARY_*.html`
- **Individual case HTML + JSON** → select module, export
- **Open printable HTML** → `/reports/print` (print stylesheet / browser Print to PDF)

Reports include methodology, scope, root cause, remediation, before/after (when stored), and known limitations — calculated only from stored results.

---

## Known limitations

- Educational localhost lab only; not a full penetration test.
- Learning weaknesses are intentional demo hooks in `SENTINEL/vulnerable_app/lab/demos/`.
- CSRF hardening ships on the Secured edition; Learning edition intentionally omits it for simpler educational login flows where applicable.
- V5 automated result = output-handling observation; browser script execution requires manual confirmation.
- Charts and remediation % never invent data when phases or results are missing.
- Custom CSS UI (not Bootstrap/Chart.js CDN).

---

## Live demonstration procedure (suggested)

1. Seed both portal databases (`seed.py --reset` in each app folder).
2. Terminal A: Learning portal (`SENTINEL/vulnerable_app/app.py`). Terminal B: console (`SENTINEL/pentest_tool/app.py`).
3. Show `/login`, dashboard marker, `/lab-cases`.
4. Console phase **Before** → Run All → show History + a Finding Detail.
5. Stop Learning portal; start Secured portal on the same port.
6. Phase **After** → Run All → Comparison + export HTML/CSV.
7. Optionally print `/reports/print`.

Automated checks (from `SENTINEL/`):

```powershell
python -m pytest tests -q
python scripts\live_portal_check.py          # portal on :5000
python scripts\run_regression_modules.py     # console DB + live modules
python scripts\verify_report_exports.py
```

---

## Submission package

Build with:

```powershell
cd SENTINEL
python scripts\build_submission_zip.py
```

Produces `TeamID_WebSecurity.zip` (replace `TeamID` with your team identifier). Includes `vulnerable_app/`, `fixed_app/`, `pentest_tool/`, `evidence/`, `requirements.txt`, root `README.md`, and supporting docs. Excludes `.venv`, caches, secrets, and local `*.db` files (re-seed on the judge machine).
