"""CLI script to initialize or reset the Helping Hands SQLite database."""

from __future__ import annotations

import argparse
from pathlib import Path

from database import DEFAULT_DB_PATH, fetch_dashboard_snapshot, init_db


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Initialize or reset the Helping Hands SQLite database."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Path to SQLite database file.",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop existing tables and re-seed sample data.",
    )
    args = parser.parse_args()

    init_db(db_path=args.db, reset=args.reset)
    snapshot = fetch_dashboard_snapshot(db_path=args.db)
    print(f"Database ready at {args.db}")
    print(f"Seeded stats: {snapshot['stats']}")


if __name__ == "__main__":
    main()
