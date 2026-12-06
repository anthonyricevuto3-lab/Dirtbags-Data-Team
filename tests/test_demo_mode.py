"""Public demo must stay isolated from local roster files."""

import os

from src.profiles.team_config import (
    clear_team_config_cache,
    demo_mode,
    get_allowed_players,
    load_active_roster,
)


def test_demo_mode_uses_example_roster(monkeypatch):
    monkeypatch.setenv("DIRTBAGS_DEMO", "1")
    clear_team_config_cache()
    assert demo_mode() is True
    assert load_active_roster() == []
    assert get_allowed_players() == [("Benny", "Rodriguez"), ("Pablo", "Sanchez")]
    monkeypatch.delenv("DIRTBAGS_DEMO", raising=False)
    clear_team_config_cache()
