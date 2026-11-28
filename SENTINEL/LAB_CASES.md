# SENTINEL Educational Security Cases

Authorized university laboratory documentation. Fictional accounts, harmless data, and **localhost only** (`127.0.0.1`).

The Learning Edition (`vulnerable_app/`) and Secured Edition (`fixed_app/`) are **independent applications** with the same user-facing routes and interface design, separate databases, and separate session cookies.

Instructor-approved demonstration modules integrate through `vulnerable_app/lab/demos/`. Until those modules alter behavior, both portals preserve a legitimate employee workflow.

**Never publicly deploy the Learning Edition.**

---

## Case registry summary

| ID | Title | Route | Method | Principle | Learning status | Secured status |
|---|---|---|---|---|---|---|
| V1 | SQL query safety | `/login` | POST | Parameterized queries | Demonstrable | Remediated |
| V2 | Authentication logic | `/quick-login` | POST | Consistent authentication | Demonstrable | Remediated |
| V3 | Role authorization | `/admin` | GET | Server-side RBAC | Demonstrable | Remediated |
| V4 | Object-level profile authorization | `/profile/<id>` | GET | Ownership checks | Demonstrable | Remediated |
| V5 | Output escaping | `/search` | GET | HTML autoescaping | Demonstrable | Remediated |

Machine-readable registries:

- `vulnerable_app/lab/registry.py`
- `fixed_app/lab/registry.py`

In-app views: `/lab-cases` and `/lab-cases/<id>` on either portal.

---

## V1 — SQL query safety

**Route:** `POST /login` (independent from `/quick-login`)

**Root cause (educational):** Building SQL with string concatenation or other unsafe construction lets untrusted input change query structure.

**Security principle:** Use parameterized / bound queries. Verify passwords with a dedicated comparison (Werkzeug hashes in the secured edition).

**Expected remediation:** Parameterized username lookup + hash verification; reject invalid credentials without establishing a session.

**Relevant files:**

- Learning: `vulnerable_app/services/auth.py` → `authenticate_standard_login`
- Secured: `fixed_app/services/auth.py` → `authenticate_standard_login` + `database.get_user_by_username`
- Integration: `vulnerable_app/lab/demos/v1_sql_query_safety.py`

**Evidence:** `evidence/before/V1.md` → `evidence/after/V1.md`

---

## V2 — Authentication logic

**Route:** `POST /quick-login` (assessed separately from V1)

**Root cause (educational):** Alternate login paths that skip or weaken credential checks create authentication bypass opportunities.

**Security principle:** Every authentication entry point must enforce equivalent credential validation.

**Expected remediation:** `/quick-login` calls `authenticate_quick_login`, which applies the same rules as the secured verifier (require username + password; reject missing/incorrect secrets).

**Relevant files:**

- Learning: `vulnerable_app/routes/auth.py` (`quick_login`) + `authenticate_quick_login`
- Secured: `fixed_app/routes/auth.py` + `authenticate_quick_login`
- Integration: `vulnerable_app/lab/demos/v2_authentication_logic.py`

**Evidence:** `evidence/before/V2.md` → `evidence/after/V2.md`

---

## V3 — Role authorization

**Route:** `GET /admin`

**Root cause (educational):** Trusting client-supplied role values or missing server-side checks exposes administrative functions.

**Security principle:** Authorize from trusted server-side session identity and database role.

**Expected remediation:** `admin_required` loads the user from the database and allows only `role == admin`. Employees receive HTTP 403 without `SENTINEL-ADMIN-ACCESS-GRANTED`.

**Relevant files:**

- `*/routes/portal.py` (`/admin`)
- `*/services/auth.py` (`admin_required`)
- Integration: `vulnerable_app/lab/demos/v3_role_authorization.py`

**Evidence:** `evidence/before/V3.md` → `evidence/after/V3.md`

---

## V4 — Object-level profile authorization

**Route:** `GET /profile/<id>`

**Root cause (educational):** Direct object references without ownership checks leak other users’ records.

**Security principle:** Enforce object-level authorization (owner or genuine administrator) before rendering profile details.

**Expected remediation:** `can_view_profile` permits self or admin only; denied requests return 403 without foreign profile markers.

**Relevant files:**

- `*/routes/portal.py` (`profile`)
- `*/services/auth.py` (`can_view_profile`)
- Integration: `vulnerable_app/lab/demos/v4_object_authorization.py`

**Evidence:** `evidence/before/V4.md` → `evidence/after/V4.md`

---

## V5 — Output escaping

**Route:** `GET /search?q=`

**Root cause (educational):** Inserting untrusted input into HTML without encoding enables reflected scripting in the browser.

**Security principle:** Render untrusted text through template autoescaping; never mark it safe. Distinguish raw response observation from confirmed script execution.

**Expected remediation:** Jinja2 autoescape displays the query as literal text (e.g. `&lt;…&gt;`).

**Relevant files:**

- `*/templates/portal/search.html`
- `*/routes/portal.py` (`search`)
- Integration: `vulnerable_app/lab/demos/v5_output_escaping.py`

**Evidence:** `evidence/before/V5.md` → `evidence/after/V5.md`

---

## Lab integration rules

1. Demonstrations use **fictional** accounts from `seed.py` only.
2. No credential harvesting, destructive database operations, external callbacks, arbitrary scanning, or reusable attack-payload libraries.
3. Bind portals to `127.0.0.1` only; Learning Edition shows a permanent warning banner.
4. Portal seed/reset never deletes `pentest_tool/security_results.db`.
5. Keep `/login` and `/quick-login` as separate routes so V1 and V2 stay independently assessable.

---

## Independent startup (Windows PowerShell)

```powershell
cd SENTINEL
.\.venv\Scripts\Activate.ps1

# Terminal A — Learning Edition (do not expose publicly)
cd vulnerable_app
python seed.py --reset
python app.py
# http://127.0.0.1:5000

# Terminal B — Secured Edition (stop Learning Edition first; same port)
cd ..\fixed_app
python seed.py --reset
python app.py
# http://127.0.0.1:5000
```

Identical routes on both editions: `/`, `/login`, `/quick-login`, `/dashboard`, `/admin`, `/profile/<id>`, `/search`, `/logout`, `/lab-cases`, `/health`.
