"""Build TeamID_WebSecurity.zip for competition submission.

Excludes virtualenvs, caches, secrets, and local databases.
Includes vulnerable_app/, fixed_app/, pentest_tool/, evidence/,
requirements.txt, README.md, and key documentation.
"""

from __future__ import annotations

import fnmatch
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_NAME = "TeamID_WebSecurity.zip"

INCLUDE_ROOT_FILES = {
    "requirements.txt",
    "REMEDIATION.md",
    "LAB_CASES.md",
    "FINAL_AUDIT.md",
    "MANUAL_VERIFICATION_CHECKLIST.md",
    "DEVELOPMENT_PLAN.md",
    ".env.example",
    ".gitignore",
    "start_portal.bat",
    "start_tool.bat",
    "reset_database.bat",
}

# README lives at the VisioSpark workspace root (parent of SENTINEL/).
WORKSPACE_README = ROOT.parent / "README.md"

INCLUDE_DIRS = (
    "vulnerable_app",
    "fixed_app",
    "pentest_tool",
    "evidence",
    "tests",
    "scripts",
)

EXCLUDE_DIR_NAMES = {
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".git",
    ".idea",
    ".vscode",
    "htmlcov",
    "dist",
    "build",
    "tmp",
    "temp",
    ".cache",
}

EXCLUDE_GLOBS = (
    "*.pyc",
    "*.pyo",
    "*.db",
    "*.db-journal",
    "*.sqlite",
    "*.sqlite3",
    ".env",
    "*_secret.txt",
    "*.secret",
    "*.log",
    "*.bak",
    "*.tmp",
    "TeamID_WebSecurity.zip",
)


def _excluded(path: Path) -> bool:
    parts = set(path.parts)
    if parts & EXCLUDE_DIR_NAMES:
        return True
    name = path.name
    for pattern in EXCLUDE_GLOBS:
        if fnmatch.fnmatch(name, pattern):
            return True
    # Keep evidence structure but skip huge accidental dumps if any
    if "instance" in parts and name.endswith("_secret.txt"):
        return True
    return False


def main() -> int:
    out = ROOT / OUT_NAME
    if out.exists():
        out.unlink()

    count = 0
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if WORKSPACE_README.is_file():
            zf.write(WORKSPACE_README, arcname="SENTINEL/README.md")
            count += 1

        for name in sorted(INCLUDE_ROOT_FILES):
            path = ROOT / name
            if path.is_file() and not _excluded(path):
                zf.write(path, arcname=f"SENTINEL/{name}")
                count += 1

        for dirname in INCLUDE_DIRS:
            base = ROOT / dirname
            if not base.exists():
                continue
            for path in base.rglob("*"):
                if not path.is_file():
                    continue
                if _excluded(path.relative_to(ROOT)):
                    continue
                arc = Path("SENTINEL") / path.relative_to(ROOT)
                zf.write(path, arcname=str(arc).replace("\\", "/"))
                count += 1

        # Ensure empty evidence subdirs survive
        for rel in (
            "evidence/screenshots/.gitkeep",
            "evidence/reports/.gitkeep",
        ):
            p = ROOT / rel
            if p.exists():
                continue
            # placeholder only if missing
            zf.writestr(f"SENTINEL/{rel}", "")

    print(f"Created {out} with {count} files")
    print("Rename TeamID_WebSecurity.zip using your organizer Team ID before upload.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
