# SENTINEL Secured Edition Remediation Record

Authorized university laboratory documentation for Visio Spark 2026.

This document describes remediations implemented in **`fixed_app/`** (Secured Edition).  
The educational Learning Edition in **`vulnerable_app/`** is preserved unchanged.

**Scope note:** Passing the five laboratory regression modules demonstrates that these specific controls behave as designed in the local fictional environment. It does **not** mean the application is production-secure, fully threat-modeled, or suitable for public deployment.

Target: `http://127.0.0.1:5000` · Regression console: `http://127.0.0.1:5001`

---

## V1 — Database query security

| Field | Detail |
|---|---|
| **Root cause** | Constructing SQL with string concatenation (or other unsafe assembly) of user-controlled input can alter query structure and bypass intended authentication checks. |
| **Corrected component** | `fixed_app/database.py` → `get_user_by_username()`; `fixed_app/services/auth.py` → `_secure_credentials()` / `authenticate_standard_login()`; route `POST /login` |
| **Security control** | Parameterized SQLite lookup (`WHERE username = ?`). Password verified with Werkzeug `check_password_hash`. No SQL string concatenation of credentials. Failed checks do not call `establish_session()`. |
| **Regression criteria** | Legitimate `nashwan` / documented password establishes `SENTINEL-AUTHENTICATED-USER` on `/dashboard`. Ordinary invalid credentials leave the visitor signed out (marker absent). Classification uses the identity marker, not HTTP status alone. Module **V1**. |

---

## V2 — Authentication logic

| Field | Detail |
|---|---|
| **Root cause** | Alternate authentication entry points that skip or weaken credential checks can create sessions without a correct password. |
| **Corrected component** | `fixed_app/services/auth.py` → shared `_secure_credentials()` used by `authenticate_quick_login()`; `fixed_app/routes/auth.py` → `POST /quick-login` |
| **Security control** | Both `/login` and `/quick-login` require non-empty username and password, then the same parameterized lookup + hash verification. Missing or incorrect passwords never establish a session. |
| **Regression criteria** | On a fresh session, empty and wrong passwords on `/quick-login` do not set `SENTINEL-AUTHENTICATED-USER`. Valid lab credentials do. Module **V2**. |

---

## V3 — Role authorization

| Field | Detail |
|---|---|
| **Root cause** | Trusting client-supplied role values (query/form/cookie) or skipping server-side checks exposes administrative functions. |
| **Corrected component** | `fixed_app/services/auth.py` → `current_user()` + `admin_required()`; `fixed_app/routes/portal.py` → `GET /admin` |
| **Security control** | Authenticated identity is the session `user_id`. Authoritative `role` is loaded from the database. Client `?role=` (and similar) are ignored. Only `role == admin` receives `SENTINEL-ADMIN-ACCESS-GRANTED`. |
| **Regression criteria** | Employee access to `/admin` returns 403 without admin marker; `?role=admin` does not grant access; genuine administrator login succeeds with marker. Module **V3**. |

---

## V4 — Object-level authorization

| Field | Detail |
|---|---|
| **Root cause** | Direct object references (`/profile/<id>`) without ownership checks disclose other users’ records. |
| **Corrected component** | `fixed_app/services/auth.py` → `can_view_profile()`; `fixed_app/routes/portal.py` → `GET /profile/<id>` |
| **Security control** | Authentication required. Owners may view their own profile. Genuine administrators may view authorized profiles. Unauthorized cross-account access returns 403 without foreign markers. Nonexistent IDs return 404. |
| **Regression criteria** | `nashwan` sees `SENTINEL-PROFILE-MARKER:NASHWAN-001` on `/profile/1`, is denied `/profile/2` (no `BISHU-002` marker), administrator can view `/profile/2`. Module **V4**. |

---

## V5 — Output handling

| Field | Detail |
|---|---|
| **Root cause** | Inserting untrusted input into HTML without encoding enables reflected scripting in the browser. |
| **Corrected component** | `fixed_app/app.py` (explicit Jinja2 autoescape); `fixed_app/templates/portal/search.html` (`{{ query }}`); `fixed_app/routes/portal.py` → `GET /search` |
| **Security control** | Jinja2 automatic HTML escaping enabled. Search query length-bounded and rendered as text. User-supplied values are never marked trusted HTML (`Markup` / `|safe` not used for query echo). Legitimate search still returns employee matches. |
| **Regression criteria** | Harmless markup marker appears escaped (e.g. `&lt;span…&gt;`). Raw reflection alone is not treated as confirmed script execution. Module **V5** (+ optional manual browser field). |

---

## Additional hardening (secured edition)

| Control | Implementation |
|---|---|
| Environment-based secret key | `FIXED_APP_SECRET` or `instance/fixed_app_secret.txt` via `config.py` |
| Debug mode disabled | `Config.DEBUG = False`; `app.run(debug=False)` |
| HttpOnly session cookie | `SESSION_COOKIE_HTTPONLY = True` |
| SameSite cookie policy | `SESSION_COOKIE_SAMESITE = "Lax"` |
| Session cleanup on logout | `clear_session()` → `session.clear()` |
| CSRF on state-changing forms | `services/csrf.py` + `before_request` validation; hidden field on login/logout forms; regression client uses `http_client.post_form()` |
| Input length restrictions | Username 64, password 128, search query 200 |
| Generic authentication errors | `"Invalid username or password."` (no user enumeration detail) |
| Security headers | `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, lab CSP |
| Centralized authorization | `login_required`, `admin_required`, `can_view_profile` |
| Structured error handling | HTML handlers for 400 / 403 / 404 / 405 / 500 |
| No sensitive data in logs | Auth events log outcome labels only — never passwords, tokens, or raw credentials |

---

## Compatibility

- Fictional accounts, identity markers, routes, and UI structure match the educational portal.
- Learning edition (`vulnerable_app/`) is not overwritten.
- Security Assurance dashboard modules V1–V5 remain compatible via CSRF-aware `post_form`.

## Verification commands

```text
# Functional + hardening (both editions where parametrized)
python -m pytest tests/test_portal.py tests/test_fixed_hardening.py tests/test_database.py -q

# Live secured portal + regression modules (portal on :5000)
python scripts/live_portal_check.py
python scripts/run_regression_modules.py
```
