#!/usr/bin/env python3
"""Add new Trackman CSVs to player profiles, then rebuild the PDF reports.

Usage:
    python scripts/refresh_reports.py

A CSV is new when no player profile already lists that file name. Files with
"NoFHC" in the name are skipped. After the new files are parsed, game,
bullpen, and profile PDFs are regenerated.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.profiles.profile_manager import ProfileManager


def _known_sources(profiles_dir: Path) -> set[str]:
    names = set()
    for profile_path in profiles_dir.glob("*/profile.json"):
        payload = json.loads(profile_path.read_text(encoding="utf-8"))
        for outing in payload.get("outings_metadata") or []:
            source = outing.get("source_file") or outing.get("source_path") or ""
            if source:
                names.add(Path(source).name.lower())
    return names


def new_trackman_files(csv_dir: Path, profiles_dir: Path) -> list[Path]:
    known = _known_sources(profiles_dir)
    files = []
    for path in sorted(csv_dir.glob("*.csv")):
        if "nofhc" in path.name.lower():
            continue
        if path.name.lower() not in known:
            files.append(path)
    return files


def main() -> int:
    base = Path(__file__).parent.parent
    csv_dir = base / "Trackman CSVs"
    profiles_dir = base / "PlayerProfiles"
    pending = new_trackman_files(csv_dir, profiles_dir)
    print(f"New Trackman files: {len(pending)}")
    manager = ProfileManager(profiles_dir, csv_dir)
    for path in pending:
        print(f"[PARSE] {path.name}")
        result = manager.process_csv_file(path)
        details = result.get("details") or [result]
        wrote = False
        for item in details:
            if item.get("success"):
                wrote = True
                print(f"  {item.get('player')}: {item.get('pitches')} pitches, {item.get('total_outings')} outings")
            elif item.get("error"):
                print(f"  skipped: {item.get('error')}")
        if not wrote and not result.get("success"):
            print(f"  no roster pitchers added from {path.name}")

    reports = Path(__file__).parent / "generate_preview_reports.py"
    print("[REPORTS] Rebuilding game, bullpen, and profile PDFs")
    subprocess.run([sys.executable, str(reports)], check=True)
    print("[COMPLETE]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
