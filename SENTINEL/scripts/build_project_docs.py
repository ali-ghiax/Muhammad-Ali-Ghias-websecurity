"""Generate SENTINEL PowerPoint + Word overview on the VisioSpark desktop folder."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PptRGB
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches as PInches
from pptx.util import Pt as PPt

OUT_DIR = Path(r"C:\Users\muham\OneDrive\Desktop\VisioSpark")
PPT_PATH = OUT_DIR / "SENTINEL_Project_Presentation.pptx"
DOC_PATH = OUT_DIR / "SENTINEL_Project_Demonstration.docx"

# Colors
NAVY = PptRGB(0x0F, 0x17, 0x2A)
BLUE = PptRGB(0x1D, 0x4E, 0xD8)
GRAY = PptRGB(0x47, 0x55, 0x69)
WHITE = PptRGB(0xFF, 0xFF, 0xFF)


def _set_run(run, size=18, bold=False, color=NAVY):
    run.font.size = PPt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Calibri"


def add_title_slide(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    # background bar
    shape = slide.shapes.add_shape(
        1, PInches(0), PInches(0), PInches(13.333), PInches(7.5)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()

    box = slide.shapes.add_textbox(PInches(0.8), PInches(2.2), PInches(11.5), PInches(1.2))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    run = p.add_run()
    run.text = title
    _set_run(run, 40, True, WHITE)

    box2 = slide.shapes.add_textbox(PInches(0.8), PInches(3.5), PInches(11.5), PInches(1.5))
    tf2 = box2.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    run2 = p2.add_run()
    run2.text = subtitle
    _set_run(run2, 20, False, PptRGB(0xCB, 0xD5, 0xE1))
    return slide


def add_content_slide(prs, title, bullets):
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # top accent
    bar = slide.shapes.add_shape(1, PInches(0), PInches(0), PInches(13.333), PInches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    title_box = slide.shapes.add_textbox(PInches(0.7), PInches(0.35), PInches(12), PInches(0.7))
    tr = title_box.text_frame.paragraphs[0].add_run()
    tr.text = title
    _set_run(tr, 28, True, NAVY)

    body = slide.shapes.add_textbox(PInches(0.7), PInches(1.2), PInches(12), PInches(5.8))
    tf = body.text_frame
    tf.word_wrap = True
    for i, line in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 0
        p.space_after = PPt(10)
        run = p.add_run()
        run.text = f"•  {line}"
        _set_run(run, 18, False, GRAY)
    return slide


def build_pptx() -> None:
    prs = Presentation()
    prs.slide_width = PInches(13.333)
    prs.slide_height = PInches(7.5)

    add_title_slide(
        prs,
        "SENTINEL",
        "Web Security Assurance Platform\nVisio Spark · Educational Laboratory Project",
    )

    add_content_slide(
        prs,
        "What is SENTINEL?",
        [
            "An authorized university lab project for learning web security.",
            "It includes a fake employee portal and a security testing dashboard.",
            "Uses only fictional accounts and runs on localhost (127.0.0.1).",
            "Built for demonstration and competition — not for public/production use.",
        ],
    )

    add_content_slide(
        prs,
        "Project Goals",
        [
            "Show common web weaknesses in a safe Learning Edition portal.",
            "Show the same portal after remediations (Secured Edition).",
            "Run automated checks and compare before vs after results.",
            "Store evidence and export CSV / JSON / HTML reports.",
            "Prove understanding of real security controls with working software.",
        ],
    )

    add_content_slide(
        prs,
        "The Two Applications You Run",
        [
            "1) Employee Portal — http://127.0.0.1:5000",
            "    Login, dashboard, profile, search, admin pages (fictional staff).",
            "2) Security Assurance Console — http://127.0.0.1:5001",
            "    Runs five security modules, shows history, evidence, and reports.",
            "Only one portal edition runs on port 5000 at a time (Learning or Secured).",
        ],
    )

    add_content_slide(
        prs,
        "How It Works (Simple Flow)",
        [
            "Seed the databases with three fictional lab accounts.",
            "Start Learning Edition portal on :5000 and the console on :5001.",
            "In the console, set phase = Before remediation → Run All Tests.",
            "Stop Learning portal; start Secured Edition on :5000.",
            "Set phase = After remediation → Run All Tests again.",
            "Open Comparison + Reports to see what was fixed.",
        ],
    )

    add_content_slide(
        prs,
        "Five Security Test Modules (V1–V5)",
        [
            "V1 — SQL Query Safety (login / credential handling)",
            "V2 — Authentication Validation (quick-login independence)",
            "V3 — Role Authorization (employee vs admin access)",
            "V4 — Profile Access Control (IDOR / object-level access)",
            "V5 — Output Escaping (search reflection / XSS-safe rendering)",
            "Each module returns: VULNERABLE · NOT VULNERABLE · INCONCLUSIVE/ERROR",
        ],
    )

    add_content_slide(
        prs,
        "Technology Used",
        [
            "Python 3.12 + Flask 3 (backend web framework)",
            "Jinja2 templates + HTML5 / CSS3 / vanilla JavaScript (UI)",
            "SQLite databases (users.db + security_results.db)",
            "Werkzeug (password hashing in Secured Edition)",
            "Requests library (console safely calls the local portal only)",
            "Pytest (automated regression tests)",
        ],
    )

    add_content_slide(
        prs,
        "Why These Technologies?",
        [
            "Flask: lightweight, clear, easy to explain and demo for a lab project.",
            "SQLite: zero-setup local database; perfect for competition machines.",
            "Werkzeug hashes: industry-standard password storage for the secured portal.",
            "Requests + localhost allowlist: realistic testing without attacking the internet.",
            "Custom CSS (no heavy UI CDN): reliable offline demos and consistent branding.",
            "Pytest: proves features still work after remediations.",
        ],
    )

    add_content_slide(
        prs,
        "Why This Design Matters",
        [
            "Separate Learning vs Secured apps = clean before/after comparison.",
            "Separate databases and cookies prevent session mix-ups.",
            "Console never invents findings — results come from real stored runs.",
            "Localhost-only binding keeps the educational weaknesses off the public internet.",
            "Evidence + exports support transparent academic demonstration.",
        ],
    )

    add_content_slide(
        prs,
        "Lab Accounts (Fictional Only)",
        [
            "nashwan / GhiasLab#2026 — employee (Nashwan Abbas)",
            "Bishu / BishuLab#2026 — employee",
            "administrator / AdminLab#2026 — admin (Muhammad Ali Ghias)",
            "Never use real personal passwords in this system.",
        ],
    )

    add_content_slide(
        prs,
        "Key Takeaway",
        [
            "SENTINEL is a complete local web-security teaching platform.",
            "It demonstrates vulnerability → remediation → verification as a full loop.",
            "Passing V1–V5 means these lab controls work locally — not “production secure.”",
            "Thank you — questions welcome.",
        ],
    )

    prs.save(PPT_PATH)
    print(f"Wrote {PPT_PATH}")


def _add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)


def _p(doc, text, bold=False):
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.bold = bold
    run.font.name = "Calibri"
    run.font.size = Pt(11)
    para.paragraph_format.space_after = Pt(8)
    return para


def build_docx() -> None:
    doc = Document()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("SENTINEL")
    r.bold = True
    r.font.size = Pt(28)
    r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)

    st = doc.add_paragraph()
    st.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sr = st.add_run(
        "Web Security Assurance Platform\n"
        "Project Demonstration Document — Visio Spark Educational Laboratory"
    )
    sr.font.size = Pt(12)
    sr.font.color.rgb = RGBColor(0x47, 0x55, 0x69)

    _p(
        doc,
        "This document explains what SENTINEL is, how it works, which technologies "
        "were used, and why those choices were made. It is intended for demonstration, "
        "viva, and submission support.",
    )

    _add_heading(doc, "1. Project Overview", 1)
    _p(
        doc,
        "SENTINEL is an authorized educational web-security laboratory built for a "
        "university competition (Visio Spark). It simulates a small employee portal and "
        "a security assessment console. All data is fictional, and the system is "
        "restricted to localhost (127.0.0.1) so educational weaknesses are never exposed "
        "to the public internet.",
    )
    _p(
        doc,
        "Important: passing the five laboratory checks (V1–V5) means the demonstrated "
        "controls work in this local environment. It does not mean the application is "
        "production-secure.",
    )

    _add_heading(doc, "2. What SENTINEL Contains", 1)
    _p(doc, "The project has three software components:", bold=True)
    _p(
        doc,
        "1) Learning Edition employee portal (vulnerable_app) — intentionally includes "
        "five educational weaknesses so students can observe insecure behavior safely.",
    )
    _p(
        doc,
        "2) Secured Edition employee portal (fixed_app) — same user experience and routes, "
        "but with remediations applied (hashed passwords, authorization checks, escaping, CSRF, etc.).",
    )
    _p(
        doc,
        "3) Security Assurance console (pentest_tool) — dashboard that runs five independent "
        "regression modules against the portal, stores evidence, compares before/after phases, "
        "and exports reports.",
    )

    _add_heading(doc, "3. How the System Works", 1)
    _add_heading(doc, "3.1 Architecture (simple)", 2)
    _p(
        doc,
        "A browser opens two local services:\n"
        "• http://127.0.0.1:5000 → Employee portal (Learning OR Secured)\n"
        "• http://127.0.0.1:5001 → Security Assurance console\n\n"
        "The console uses a bounded HTTP client that is allowlisted to talk only to "
        "127.0.0.1:5000. It cannot target external systems.",
    )
    _add_heading(doc, "3.2 Databases", 2)
    _p(
        doc,
        "• Each portal has its own SQLite users.db and its own session cookie.\n"
        "• The console stores assessment results in security_results.db.\n"
        "• Portal reset does not wipe assessment history unless that results database is deleted separately.",
    )
    _add_heading(doc, "3.3 Demonstration workflow", 2)
    _p(
        doc,
        "Typical live demonstration steps:\n"
        "1. Create/activate the Python virtual environment and install requirements.txt.\n"
        "2. Seed both portal databases (seed.py --reset in vulnerable_app and fixed_app).\n"
        "3. Start Learning Edition on port 5000 and the console on port 5001.\n"
        "4. In console Settings, choose “Before remediation”, then run all five modules.\n"
        "5. Stop Learning Edition; start Secured Edition on port 5000.\n"
        "6. Choose “After remediation”, run all modules again.\n"
        "7. Review Overview, Comparison, Evidence Centre, and export Reports (CSV/JSON/HTML).",
    )

    _add_heading(doc, "4. Employee Portal Features", 1)
    _p(
        doc,
        "The portal behaves like a small internal employee workspace:\n"
        "• Standard login and independent quick-login routes\n"
        "• Authenticated dashboard with identity markers\n"
        "• Profile pages with access control rules\n"
        "• Employee search\n"
        "• Admin directory (admin role only in Secured Edition)\n"
        "• Lab cases and security information pages for teaching context\n"
        "• Logout confirmation dialog",
    )

    _add_heading(doc, "5. Security Modules Explained", 1)
    _p(doc, "V1 — SQL Query Safety: checks login credential handling and authenticated identity markers.")
    _p(doc, "V2 — Authentication Validation: verifies /quick-login independently rejects missing/wrong secrets when secured.")
    _p(doc, "V3 — Role Authorization: confirms employees cannot reach admin pages; admins can.")
    _p(doc, "V4 — Profile Access Control: verifies users cannot freely read another employee’s private profile marker.")
    _p(doc, "V5 — Output Escaping: checks that search output escapes markup instead of reflecting raw HTML.")
    _p(
        doc,
        "Module outcomes are classified as VULNERABLE, NOT VULNERABLE, or INCONCLUSIVE/ERROR. "
        "The UI does not invent success; it displays stored results only.",
    )

    _add_heading(doc, "6. Technologies Used", 1)
    _p(
        doc,
        "• Language/runtime: Python 3.11+ (tested on 3.12)\n"
        "• Web framework: Flask 3 + Jinja2\n"
        "• Security utilities: Werkzeug password hashing (Secured Edition)\n"
        "• Database: SQLite3\n"
        "• HTTP client (console → portal): Requests with timeouts and localhost allowlisting\n"
        "• Frontend: HTML5, CSS3 design system, vanilla JavaScript (Lucide-style inline SVG icons)\n"
        "• Testing: Pytest automated suite\n"
        "• Packaging/docs: README, LAB_CASES, REMEDIATION, FINAL_AUDIT, submission zip builder",
    )

    _add_heading(doc, "7. Why These Technologies Were Chosen", 1)
    _p(
        doc,
        "Flask was chosen because it is lightweight and transparent for academic demos. "
        "Students and judges can follow routes, templates, and auth logic without a heavy framework.",
    )
    _p(
        doc,
        "SQLite was chosen for zero-configuration local persistence. Judges can reset databases "
        "quickly with seed scripts, which is ideal for competition machines.",
    )
    _p(
        doc,
        "Werkzeug hashing demonstrates secure password storage in the Secured Edition, while the "
        "Learning Edition intentionally keeps weaker educational behavior for before-remediation demos.",
    )
    _p(
        doc,
        "Requests with a localhost allowlist models realistic automated assessment without enabling "
        "external scanning or attack-payload libraries.",
    )
    _p(
        doc,
        "A custom CSS design system (instead of CDN UI kits) keeps the demo offline-reliable and "
        "visually consistent for both light portal and dark console themes.",
    )
    _p(
        doc,
        "Pytest provides regression confidence that remediations and portal behavior remain correct "
        "after changes.",
    )

    _add_heading(doc, "8. Fictional Laboratory Accounts", 1)
    _p(
        doc,
        "• nashwan / GhiasLab#2026 — employee — Nashwan Abbas — nashwan@example.test\n"
        "• Bishu / BishuLab#2026 — employee — Bashair Shah Kaka khel — bishun@example.test\n"
        "• administrator / AdminLab#2026 — admin — Muhammad Ali Ghias — ghias@example.com\n\n"
        "These credentials are competition-only and must never be replaced with real-world passwords.",
    )

    _add_heading(doc, "9. Security Scope and Ethics", 1)
    _p(
        doc,
        "SENTINEL binds only to 127.0.0.1. External hosts are rejected. Evidence redacts secrets. "
        "Learning Edition weaknesses exist for teaching and must never be deployed publicly. "
        "All assessments are against fictional accounts on the local portal only.",
    )

    _add_heading(doc, "10. Demonstration Checklist (Quick)", 1)
    _p(
        doc,
        "□ Install requirements and activate venv\n"
        "□ Seed Learning and Secured databases\n"
        "□ Run Learning portal (:5000) + console (:5001)\n"
        "□ Before-remediation Run All → review findings\n"
        "□ Switch to Secured portal\n"
        "□ After-remediation Run All → review comparison/reports\n"
        "□ Show that buttons, navigation, exports, and empty/error states work\n"
        "□ Mention that local pass ≠ production security claim",
    )

    _add_heading(doc, "11. Conclusion", 1)
    _p(
        doc,
        "SENTINEL delivers a complete educational loop: observe insecure behavior, apply "
        "remediations, and verify improvement with an evidence-backed assessment console. "
        "It is suitable for academic demonstration when run locally with the provided fictional accounts.",
    )

    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = footer.add_run("\n— End of demonstration document —")
    fr.italic = True
    fr.font.size = Pt(10)
    fr.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)

    doc.save(DOC_PATH)
    print(f"Wrote {DOC_PATH}")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_pptx()
    build_docx()
