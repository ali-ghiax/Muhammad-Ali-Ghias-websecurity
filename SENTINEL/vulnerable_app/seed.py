"""Repeatable seed for the learning-edition users database.

Competition-only fictional accounts — never use these credentials outside the lab.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from database import (
    PROFILE_MARKERS,
    count_users,
    init_db,
    insert_user,
    reset_db,
    db_session,
)

# ---------------------------------------------------------------------------
# Documented competition-only dummy credentials (learning edition)
# ---------------------------------------------------------------------------
# Username        | Password          | Role
# nashwan         | GhiasLab#2026     | employee
# Bishu           | BishuLab#2026     | employee
# administrator   | AdminLab#2026     | admin
# ---------------------------------------------------------------------------

SEED_USERS = [
    {
        "id": 1,
        "username": "nashwan",
        "password": "GhiasLab#2026",
        "role": "employee",
        "display_name": "Nashwan Abbas",
        "email": "nashwan@example.test",
    },
    {
        "id": 2,
        "username": "Bishu",
        "password": "BishuLab#2026",
        "role": "employee",
        "display_name": "Bashair Shah Kaka khel",
        "email": "bishun@example.test",
    },
    {
        "id": 3,
        "username": "administrator",
        "password": "AdminLab#2026",
        "role": "admin",
        "display_name": "Muhammad Ali Ghias",
        "email": "Ghias@example.com",
    },
]

CREDENTIALS_DOC = f"""
SENTINEL laboratory credentials (fictional / competition-only)
==============================================================
ID  Username         Password         Role       Profile marker
1   nashwan          GhiasLab#2026    employee   {PROFILE_MARKERS[1]}
2   Bishu            BishuLab#2026    employee   {PROFILE_MARKERS[2]}
3   administrator    AdminLab#2026    admin      {PROFILE_MARKERS[3]}

Emails use synthetic @example.test / @example.com domains only.
Learning edition stores laboratory passwords for demonstration stages.
""".strip()


def seed_users(db_path: Path | None = None, *, reset: bool = False) -> int:
    """Initialize (or reset) and seed exactly three fictional accounts."""
    if reset:
        reset_db(db_path)
    else:
        init_db(db_path)
        existing = count_users(db_path)
        if existing:
            return existing

    # Ensure deterministic IDs even if leftover rows somehow remain.
    with db_session(db_path) as conn:
        conn.execute("DELETE FROM users")

    for user in SEED_USERS:
        insert_user(user, db_path)

    return len(SEED_USERS)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Seed SENTINEL learning portal database (fictional accounts only)"
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop and recreate users before seeding (portal DB only)",
    )
    parser.add_argument(
        "--show-credentials",
        action="store_true",
        help="Print documented competition-only dummy credentials",
    )
    args = parser.parse_args()

    if args.show_credentials and not args.reset:
        print(CREDENTIALS_DOC)
        return

    count = seed_users(reset=args.reset)
    print(f"[vulnerable_app] Seeded {count} fictional laboratory users.")
    print(CREDENTIALS_DOC)


if __name__ == "__main__":
    main()
