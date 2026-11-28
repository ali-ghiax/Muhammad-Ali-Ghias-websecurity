# SENTINEL – Development Progress Checklist

Authorized university laboratory project. Fictional accounts and localhost only.

## Stage 1 — Foundation

- [x] Project directory structure
- [x] `requirements.txt` and `.gitignore`
- [x] `.env.example` (no real secrets committed)
- [x] Learning portal (`vulnerable_app`) app factory + config
- [x] Secured portal (`fixed_app`) app factory + config
- [x] Assessment console (`pentest_tool`) app factory + config
- [x] Separate SQLite databases and session cookie names
- [x] Loopback bind enforcement (`127.0.0.1`)
- [x] Debug mode disabled by default
- [x] Centralized exception handlers (400/403/404/405/500; console also 429)
- [x] Health and readiness endpoints
- [x] Console target probe for fixed `http://127.0.0.1:5000`
- [x] Windows startup / reset scripts
- [x] Foundation smoke tests
- [x] README installation notes

## Stage 2 — Database layer (current)

- [x] `users` schema (`id`, `username`, `password`, `role`, `display_name`, `email`)
- [x] Separate `users.db` per portal edition
- [x] Connection management with automatic cleanup
- [x] Parameterized queries for lookups/inserts
- [x] Repeatable seed + safe portal-only reset
- [x] User and profile lookup helpers
- [x] Unique profile markers per fictional employee
- [x] Input validation and structured DB errors
- [x] Werkzeug password hashing in secured edition
- [x] Automated database tests

## Stage 3 — Employee portal UI and routes

- [x] Login / quick-login / dashboard / admin / profile / search / logout
- [x] Enterprise light design system (responsive layout)
- [x] Reusable Jinja components (sidebar, topbar, breadcrumbs, avatar, alerts, dialogs)
- [x] Authenticated workflow markers
- [x] Portal workflow automated tests

## Stage 3b — Lab case registry and integration (current)

- [x] Independent portals with identical routes/UI, separate DBs
- [x] Case registry (V1–V5) with required metadata fields
- [x] `/login` and `/quick-login` kept independently assessable
- [x] Instructor-approved demo integration stubs under `vulnerable_app/lab/demos/`
- [x] Learning Edition public-deployment warning banner
- [x] `LAB_CASES.md` root-cause / principle / remediation docs
- [x] Evidence placeholders under `evidence/before` and `evidence/after`
- [ ] Instructor-approved demonstration implementations (when supplied)

## Stage 4 — SENTINEL Security Assurance console

- [x] Dark enterprise dashboard UI (Overview → Settings)
- [x] Five module cards with Run Test / Run All
- [x] Assessment phase selector (before/after remediation)
- [x] Read-only target http://127.0.0.1:5000
- [x] V1–V5 defensive verification modules + persistence
- [x] Overview stats from real DB (empty states when none)
- [x] History, comparison, evidence, reports pages
- [x] Hard-coded scope + Requests integration services
- [x] TestResult model + classification normalization
- [x] Session isolation, budgets, timeouts, redirect validation
- [x] Automated scope/transport/classification tests
- [ ] Richer export formats / screenshot uploads (later)

## Stage 5 — Secured remediations + regression (pending)

- [ ] Parameterized queries, hashing, RBAC, ownership, output escaping
- [ ] Before/after comparison and regression suite
- [ ] Submission packaging

## Notes

- Do not implement remaining modules before the corresponding development chunk.
- Portal seed/reset must never erase `pentest_tool/security_results.db`.
- Never bind to `0.0.0.0` or expose the learning edition publicly.
