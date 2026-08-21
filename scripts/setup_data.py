#!/usr/bin/env python3
"""
scripts/setup_data.py — One-time data setup helper.

Copies the UniHack sample dataset CSV into the expected location:
    Unihack_ Sample Dataset - Input.csv  →  data/raw/input.csv

Run once after cloning:
    python scripts/setup_data.py
"""

import os
import shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

SOURCE = os.path.join(ROOT, "Unihack_ Sample Dataset - Input.csv")
DEST_DIR = os.path.join(ROOT, "data", "raw")
DEST = os.path.join(DEST_DIR, "input.csv")


def main() -> None:
    # Create destination directory if missing
    os.makedirs(DEST_DIR, exist_ok=True)

    if os.path.exists(DEST):
        print(f"✅ data/raw/input.csv already exists — nothing to do.")
        return

    if not os.path.exists(SOURCE):
        print(
            "⚠️  Source file not found:\n"
            f"   {SOURCE}\n\n"
            "   Please ensure the UniHack sample dataset CSV is in the project root\n"
            "   and then re-run this script."
        )
        return

    shutil.copy2(SOURCE, DEST)
    print(f"✅ Copied:\n   {SOURCE}\n → {DEST}")


if __name__ == "__main__":
    main()
