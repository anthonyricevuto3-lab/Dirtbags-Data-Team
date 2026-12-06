#!/usr/bin/env python3
"""Run the public synthetic demo end-to-end without real Trackman data.

Uses only tests/fixtures/*.csv and config/team.example.yaml. Writes PDFs to
demo/output/. Never reads Trackman CSVs/, PlayerProfiles/, team.local.yaml,
or active_roster.txt from the real local workspace.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures"
WORKSPACE = ROOT / "demo" / "workspace"
OUTPUT = ROOT / "demo" / "output"
FIXTURE_FILES = (
    "demo_game_rodriguez.csv",
    "demo_bullpen_sanchez.csv",
    "demo_game_sanchez.csv",
)


def _clear_dir(path: Path) -> None:
    if not path.exists():
        return
    try:
        shutil.rmtree(path)
    except PermissionError:
        # Windows/OneDrive can lock prior demo folders; clear contents instead.
        for child in path.rglob("*"):
            if child.is_file():
                try:
                    child.unlink()
                except PermissionError:
                    pass
        for child in sorted(path.rglob("*"), reverse=True):
            if child.is_dir():
                try:
                    child.rmdir()
                except OSError:
                    pass
        try:
            path.rmdir()
        except OSError:
            pass


def _prepare_workspace() -> tuple[Path, Path]:
    _clear_dir(WORKSPACE)
    _clear_dir(OUTPUT)
    csv_dir = WORKSPACE / "Trackman CSVs"
    profiles_dir = WORKSPACE / "PlayerProfiles"
    csv_dir.mkdir(parents=True, exist_ok=True)
    profiles_dir.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name in FIXTURE_FILES:
        source = FIXTURES / name
        if not source.exists():
            raise FileNotFoundError(f"Missing demo fixture: {source}")
        shutil.copy2(source, csv_dir / name)
    return csv_dir, profiles_dir


def _assert_isolated() -> None:
    """Refuse to run if someone pointed this at the real team folders."""
    real_csv = (ROOT / "Trackman CSVs").resolve()
    real_profiles = (ROOT / "PlayerProfiles").resolve()
    workspace = WORKSPACE.resolve()
    if real_csv == (workspace / "Trackman CSVs").resolve():
        raise RuntimeError("Demo workspace collides with real Trackman CSVs/")
    if real_profiles == (workspace / "PlayerProfiles").resolve():
        raise RuntimeError("Demo workspace collides with real PlayerProfiles/")


def main() -> int:
    os.environ["DIRTBAGS_DEMO"] = "1"
    sys.path.insert(0, str(ROOT))

    from src.profiles.profile_manager import ProfileManager
    from src.profiles.team_config import clear_team_config_cache, get_allowed_players

    clear_team_config_cache()
    allowed = get_allowed_players()
    if ("Benny", "Rodriguez") not in allowed or ("Pablo", "Sanchez") not in allowed:
        raise SystemExit(f"Demo roster expected Rodriguez and Sanchez, got {allowed}")

    _assert_isolated()
    csv_dir, profiles_dir = _prepare_workspace()
    print(f"[DEMO] workspace {WORKSPACE}")
    print(f"[DEMO] allowed players: {', '.join(f'{f} {l}' for f, l in allowed)}")

    manager = ProfileManager(profiles_dir, csv_dir)
    for path in sorted(csv_dir.glob("*.csv")):
        print(f"[PARSE] {path.name}")
        result = manager.process_csv_file(path)
        details = result.get("details") or [result]
        for item in details:
            if item.get("success"):
                print(f"  {item.get('player')}: {item.get('pitches')} pitches")
            elif item.get("error"):
                print(f"  skipped: {item.get('error')}")

    reports = ROOT / "scripts" / "generate_preview_reports.py"
    print("[REPORTS] Building demo PDFs")
    subprocess.run(
        [sys.executable, str(reports), "--base", str(WORKSPACE)],
        check=True,
        cwd=str(ROOT),
        env={**os.environ, "DIRTBAGS_DEMO": "1"},
    )

    copied = []
    for pdf in sorted(profiles_dir.glob("*/*.pdf")):
        target = OUTPUT / f"{pdf.parent.name}__{pdf.name}"
        shutil.copy2(pdf, target)
        copied.append(target)

    if not copied:
        raise SystemExit("Demo produced no PDFs")

    print(f"[OUTPUT] {len(copied)} PDFs in {OUTPUT}")
    for path in copied:
        print(f"  {path.relative_to(ROOT)}")
    print("[COMPLETE]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
