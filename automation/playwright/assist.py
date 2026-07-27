#!/usr/bin/env python3
"""CLI wrapper for Playwright assist sessions."""

from __future__ import annotations

import argparse
from pathlib import Path

from career_os.automation_bridge import prepare_session


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare Playwright assist session (never submits)")
    parser.add_argument("folder", type=Path, help="generated/applications/<pack> folder")
    parser.add_argument("--headless", action="store_true")
    args = parser.parse_args()
    root = Path.cwd()
    path = prepare_session(root, args.folder, headless=args.headless)
    print(path)


if __name__ == "__main__":
    main()
