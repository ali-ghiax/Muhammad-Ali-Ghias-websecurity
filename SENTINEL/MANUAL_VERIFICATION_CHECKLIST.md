# SENTINEL Manual Verification Checklist

Use this for requirements that automated pytest cannot fully establish (visual QA, live demo timing, browser behavior).

Mark each item: ☐ pending · ☑ observed · ✗ failed

## Environment

- [ ] Only `127.0.0.1` is used (no LAN/public bind).
- [ ] Learning and Secured portals are started **sequentially** on port 5000 (never both at once).
- [ ] Assurance console remains on port 5001 while switching portals.
- [ ] Fresh `seed.py --reset` completed in both portal directories before the demo.

## Employee portal (each edition)

- [ ] `/login` accepts documented `nashwan` credentials and shows `SENTINEL-AUTHENTICATED-USER`.
- [ ] `/quick-login` remains a separate page/route from `/login`.
- [ ] `/dashboard` layout matches design (no clipped header/sidebar).
- [ ] `/admin` as administrator shows `SENTINEL-ADMIN-ACCESS-GRANTED`.
- [ ] `/profile/1` as nashwan shows `SENTINEL-PROFILE-MARKER:NASHWAN-001`.
- [ ] `/search?q=nashwan` returns employee results.
- [ ] Logout (POST) clears session; `/dashboard` redirects to login.
- [ ] Mobile width (~375px): no horizontal overflow; nav usable.
- [ ] No overlapping cards; spacing/typography look consistent.
- [ ] Browser developer console shows no unexpected JavaScript errors on key pages.
- [ ] All static CSS/JS assets load (no 404 for stylesheets/scripts).

## Learning vs secured (educational)

- [ ] Learning: incorrect password on `/login` still signs in (V1 demo).
- [ ] Learning: empty/wrong password on `/quick-login` can still sign in (V2 demo).
- [ ] Learning: employee can open `/admin` and see admin marker (V3 demo).
- [ ] Learning: employee can open `/profile/2` and see Bishu marker (V4 demo).
- [ ] Learning: search reflects raw markup marker unescaped (V5 demo) — record manual browser note.
- [ ] Secured: incorrect passwords rejected; employee denied `/admin` and `/profile/2`; search escapes markup.
- [ ] Secured login/logout require CSRF token (missing token → 400).

## Assurance console

- [ ] Navigation: Overview, Modules, History, Comparison, Evidence, Reports, Settings.
- [ ] Target readout is fixed `http://127.0.0.1:5000` (no external URL field accepted).
- [ ] Phase selector persists Before / After remediation.
- [ ] Individual **Run Test** shows loading then success/failure/unavailable state.
- [ ] **Run All** runs V1→V5 sequentially; overlapping run is blocked.
- [ ] History filters (search, phase, module, status, dates) and pagination work.
- [ ] Evidence Centre lists sanitized excerpts; Finding Details accepts screenshot/network/manual notes.
- [ ] Comparison shows five rows; remediation % is `n/a` until valid pairs exist.
- [ ] CSV / JSON / HTML exports download and appear under `evidence/reports/`.
- [ ] Printable report (`/reports/print`) prints with clear headings/tables.
- [ ] Empty states appear when no results exist (never fabricated success).
- [ ] Status colors: vulnerable / not vulnerable / inconclusive distinguishable.

## Evidence honesty

- [ ] No passwords, raw session cookies, or secret keys visible in UI or exports.
- [ ] Screenshots (if any) are real local captures under `evidence/screenshots/`.
- [ ] Placeholder markdown under `evidence/before|after/` not presented as live proof unless filled after a real run.

## Live competition demo

- [ ] Timing fits organizer window (seed → before Run All → switch portal → after Run All → export).
- [ ] Team ID used when renaming `TeamID_WebSecurity.zip`.
- [ ] Zip opens cleanly on a clean machine after `pip install -r requirements.txt` + seed.
