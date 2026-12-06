#!/usr/bin/env python3
"""Write fictional Trackman fixtures for the public demo. Safe to commit.

Metrics are sampled with within-pitcher noise calibrated to real Dirtbags
Trackman spreads (velo ~1.2 mph, spin ~80–150, IVB/HB ~2–4, plate loc ~0.9).
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tests" / "fixtures"
RNG = random.Random(20260320)

GAME_COLS = [
    "PitchNo",
    "Date",
    "Time",
    "PAofInning",
    "PitchofPA",
    "Pitcher",
    "PitcherId",
    "PitcherThrows",
    "PitcherTeam",
    "Batter",
    "BatterId",
    "BatterSide",
    "BatterTeam",
    "Inning",
    "Top/Bottom",
    "Outs",
    "Balls",
    "Strikes",
    "TaggedPitchType",
    "AutoPitchType",
    "PitchCall",
    "KorBB",
    "TaggedHitType",
    "PlayResult",
    "OutsOnPlay",
    "RunsScored",
    "RelSpeed",
    "SpinRate",
    "SpinAxis",
    "RelHeight",
    "RelSide",
    "Extension",
    "InducedVertBreak",
    "HorzBreak",
    "PlateLocHeight",
    "PlateLocSide",
    "VertApprAngle",
    "ExitSpeed",
    "Angle",
    "Distance",
    "Direction",
    "Bearing",
    "GameID",
]

BP_COLS = GAME_COLS + ["PracticeType", "PitchSession"]

# Within-pitcher means / stds shaped like real roster FB/SL/CH/CB samples.
RODRIGUEZ = {
    "name": "Rodriguez, Benny",
    "throws": "Right",
    "rs_sign": -1.0,
    "release": {"rh": (5.95, 0.10), "rs": (-1.85, 0.16), "ext": (6.15, 0.16)},
    "arsenal": {
        "Fastball": {
            "velo": (92.8, 1.25),
            "spin": (2260, 95),
            "axis": (215, 18),
            "ivb": (16.4, 2.8),
            "hb": (9.2, 2.6),
            "vaa": (-4.9, 0.9),
            "weight": 0.48,
        },
        "Slider": {
            "velo": (83.6, 1.35),
            "spin": (2480, 120),
            "axis": (55, 35),
            "ivb": (-1.5, 3.2),
            "hb": (4.5, 3.5),
            "vaa": (-7.6, 1.2),
            "weight": 0.28,
        },
        "ChangeUp": {
            "velo": (84.8, 1.45),
            "spin": (1720, 140),
            "axis": (230, 28),
            "ivb": (7.5, 2.6),
            "hb": (13.5, 3.0),
            "vaa": (-7.2, 1.0),
            "weight": 0.16,
        },
        "Curveball": {
            "velo": (76.5, 1.6),
            "spin": (2550, 130),
            "axis": (40, 40),
            "ivb": (-10.5, 2.8),
            "hb": (-6.5, 3.2),
            "vaa": (-9.8, 1.3),
            "weight": 0.08,
        },
    },
}

SANCHEZ = {
    "name": "Sanchez, Pablo",
    "throws": "Left",
    "rs_sign": 1.0,
    "release": {"rh": (5.72, 0.11), "rs": (1.78, 0.18), "ext": (5.95, 0.18)},
    "arsenal": {
        "Fastball": {
            "velo": (89.2, 1.35),
            "spin": (2140, 100),
            "axis": (145, 20),
            "ivb": (15.1, 2.9),
            "hb": (-10.5, 2.8),
            "vaa": (-5.2, 0.95),
            "weight": 0.50,
        },
        "Slider": {
            "velo": (80.4, 1.4),
            "spin": (2380, 130),
            "axis": (300, 40),
            "ivb": (0.5, 3.4),
            "hb": (8.8, 3.6),
            "vaa": (-8.0, 1.25),
            "weight": 0.25,
        },
        "ChangeUp": {
            "velo": (81.5, 1.5),
            "spin": (1680, 150),
            "axis": (130, 30),
            "ivb": (8.2, 2.7),
            "hb": (-13.0, 3.2),
            "vaa": (-7.5, 1.05),
            "weight": 0.18,
        },
        "Cutter": {
            "velo": (85.8, 1.3),
            "spin": (2320, 110),
            "axis": (175, 25),
            "ivb": (6.5, 2.5),
            "hb": (1.5, 2.8),
            "vaa": (-6.8, 1.0),
            "weight": 0.07,
        },
    },
}


def _gauss(mean: float, std: float, ndigits: int = 1) -> float:
    return round(RNG.gauss(mean, std), ndigits)


# Graph / metric floors used by preview reports:
# Stuff+ needs >=8 per pitch type; location panels hide below 5;
# movement ellipses need >=3; finish grade needs >=3 two-strike pitches;
# combo tables need repeated multi-pitch PAs vs both hands.
MIN_PER_TYPE = 14
MIN_BIP_PER_HAND = 8
MIN_TWO_STRIKE = 14


def _pick_type(arsenal: dict[str, dict], type_counts: dict[str, int] | None = None) -> str:
    names = list(arsenal)
    if type_counts is not None:
        short = [name for name in names if type_counts.get(name, 0) < MIN_PER_TYPE]
        if short:
            return RNG.choice(short)
    weights = [arsenal[n]["weight"] for n in names]
    return RNG.choices(names, weights=weights, k=1)[0]


def _sample_metrics(profile: dict, ptype: str) -> dict:
    arm = profile["arsenal"][ptype]
    rel = profile["release"]
    return {
        "velo": _gauss(*arm["velo"], 1),
        "spin": int(round(_gauss(*arm["spin"], 0))),
        "axis": int(round((_gauss(*arm["axis"], 0)) % 360)),
        "ivb": _gauss(*arm["ivb"], 1),
        "hb": _gauss(*arm["hb"], 1),
        "vaa": _gauss(*arm["vaa"], 1),
        "rh": _gauss(*rel["rh"], 2),
        "rs": _gauss(*rel["rs"], 2),
        "ext": _gauss(*rel["ext"], 2),
        # Plate location: real within-pitcher std ~0.8–1.0
        "pz": _gauss(2.35, 0.95, 2),
        "px": _gauss(0.0, 0.92, 2),
    }


def _batted_ball() -> dict:
    hit = RNG.choices(
        ["GroundBall", "LineDrive", "FlyBall", "Popup"],
        weights=[0.42, 0.22, 0.28, 0.08],
        k=1,
    )[0]
    if hit == "GroundBall":
        ev, la, dist = _gauss(78, 12, 1), _gauss(2, 8, 1), _gauss(55, 35, 0)
    elif hit == "LineDrive":
        ev, la, dist = _gauss(94, 9, 1), _gauss(12, 7, 1), _gauss(220, 70, 0)
    elif hit == "FlyBall":
        ev, la, dist = _gauss(90, 10, 1), _gauss(32, 10, 1), _gauss(280, 90, 0)
    else:
        ev, la, dist = _gauss(72, 10, 1), _gauss(55, 12, 1), _gauss(120, 40, 0)
    direction = _gauss(0, 28, 1)
    bearing = _gauss(direction * 0.7, 12, 1)
    # Outcome mix after contact
    result = RNG.choices(
        ["Out", "Single", "Double", "Error", "HomeRun"],
        weights=[0.72, 0.16, 0.06, 0.03, 0.03],
        k=1,
    )[0]
    if hit == "Popup":
        result = "Out"
    if result == "HomeRun":
        hit = "FlyBall"
        ev = max(ev, 98)
        la = max(la, 22)
        dist = max(dist, 350)
    outs_on = 1 if result == "Out" else 0
    return {
        "hit": hit,
        "result": result,
        "outs_on": outs_on,
        "runs": 1 if result == "HomeRun" else 0,
        "ev": ev,
        "la": la,
        "dist": max(5, int(dist)),
        "direction": direction,
        "bearing": bearing,
    }


def _choose_call(
    balls: int,
    strikes: int,
    *,
    force_bip: bool = False,
    prefer_extend: bool = False,
) -> tuple[str, str, dict | None]:
    """Return PitchCall, KorBB, optional batted-ball dict."""
    if force_bip:
        return "InPlay", "", _batted_ball()
    roll = RNG.random()
    if prefer_extend and strikes < 2 and balls < 3:
        # Advance strikes so finish / 2K panels populate, while keeping PAs long enough for combos.
        return RNG.choice(["StrikeCalled", "StrikeSwinging", "FoulBallNotFieldable"]), "", None
    if strikes == 2 and roll < 0.32:
        return "StrikeSwinging", "Strikeout", None
    if strikes == 2 and roll < 0.55:
        return "FoulBallNotFieldable", "", None
    if balls == 3 and roll < 0.30:
        return "BallCalled", "Walk", None
    if roll < 0.22:
        return "StrikeCalled", "", None
    if roll < 0.38:
        return "BallCalled", "", None
    if roll < 0.52:
        return "StrikeSwinging", "", None
    if roll < 0.66:
        return "FoulBallNotFieldable", "", None
    return "InPlay", "", _batted_ball()


def pitch(
    *,
    n: int,
    date: str,
    profile: dict,
    batter: str = "",
    side: str = "",
    inn="",
    tb="",
    outs="",
    balls=0,
    strikes=0,
    ptype: str,
    call: str,
    korbb: str = "",
    hit: str = "",
    result: str = "",
    outs_on="",
    runs="",
    metrics: dict | None = None,
    ev="",
    la="",
    dist="",
    direction="",
    bearing="",
    game="DEMO-GAME-001",
    time="15:00:00.00",
    pa=1,
    pitchof=1,
    practice: str | None = None,
    session: str | None = None,
) -> dict:
    m = metrics or _sample_metrics(profile, ptype)
    row = {
        "PitchNo": n,
        "Date": date,
        "Time": time,
        "PAofInning": pa,
        "PitchofPA": pitchof,
        "Pitcher": profile["name"],
        "PitcherId": profile["name"],
        "PitcherThrows": profile["throws"],
        "PitcherTeam": "DEM_UNI",
        "Batter": batter,
        "BatterId": batter,
        "BatterSide": side,
        "BatterTeam": "OPP_UNI" if batter else "",
        "Inning": inn,
        "Top/Bottom": tb,
        "Outs": outs,
        "Balls": balls,
        "Strikes": strikes,
        "TaggedPitchType": ptype,
        "AutoPitchType": ptype,
        "PitchCall": call,
        "KorBB": korbb,
        "TaggedHitType": hit,
        "PlayResult": result,
        "OutsOnPlay": outs_on,
        "RunsScored": runs,
        "RelSpeed": m["velo"],
        "SpinRate": m["spin"],
        "SpinAxis": m["axis"],
        "RelHeight": m["rh"],
        "RelSide": m["rs"],
        "Extension": m["ext"],
        "InducedVertBreak": m["ivb"],
        "HorzBreak": m["hb"],
        "PlateLocHeight": m["pz"],
        "PlateLocSide": m["px"],
        "VertApprAngle": m["vaa"],
        "ExitSpeed": ev,
        "Angle": la,
        "Distance": dist,
        "Direction": direction,
        "Bearing": bearing,
        "GameID": game,
    }
    if practice is not None:
        row["PracticeType"] = practice
    if session is not None:
        row["PitchSession"] = session
    return row


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows -> {path.relative_to(ROOT)}")


def _advance_count(balls: int, strikes: int, call: str, korbb: str) -> tuple[int, int, bool]:
    """Return new balls, strikes, and whether PA ended."""
    if korbb:
        return 0, 0, True
    if call == "InPlay":
        return 0, 0, True
    if call == "BallCalled":
        balls += 1
        if balls >= 4:
            return 0, 0, True
        return balls, strikes, False
    if call in {"StrikeCalled", "StrikeSwinging"}:
        strikes += 1
        if strikes >= 3:
            return 0, 0, True
        return balls, strikes, False
    if call.startswith("Foul"):
        if strikes < 2:
            strikes += 1
        return balls, strikes, False
    return balls, strikes, False


def build_game(
    profile: dict,
    *,
    date: str,
    game: str,
    n_pitches: int,
    tb: str = "Top",
) -> list[dict]:
    rows: list[dict] = []
    n = 1
    inn = 1
    outs = 0
    balls = 0
    strikes = 0
    pa = 1
    pitchof = 1
    batter_i = 1
    type_counts = {name: 0 for name in profile["arsenal"]}
    bip_by_hand = {"Left": 0, "Right": 0}
    two_strike = 0
    while n <= n_pitches:
        # ~40% LHH so both spray / combo / platoon panels fill.
        side = "Left" if (batter_i % 5 in {0, 2} or bip_by_hand["Left"] < MIN_BIP_PER_HAND) and not (
            bip_by_hand["Right"] < MIN_BIP_PER_HAND and batter_i % 2 == 0
        ) else "Right"
        if bip_by_hand["Left"] < MIN_BIP_PER_HAND and bip_by_hand["Right"] >= MIN_BIP_PER_HAND:
            side = "Left"
        elif bip_by_hand["Right"] < MIN_BIP_PER_HAND and bip_by_hand["Left"] >= MIN_BIP_PER_HAND:
            side = "Right"
        batter = f"Visitor, {batter_i}" if tb == "Top" else f"Opp, {batter_i}"
        ptype = _pick_type(profile["arsenal"], type_counts)
        need_bip = bip_by_hand[side] < MIN_BIP_PER_HAND and pitchof >= 2
        prefer_extend = pitchof < 3 or two_strike < MIN_TWO_STRIKE
        call, korbb, bip = _choose_call(
            balls,
            strikes,
            force_bip=need_bip and strikes >= 1,
            prefer_extend=prefer_extend and not need_bip,
        )
        kwargs: dict = {
            "n": n,
            "date": date,
            "profile": profile,
            "batter": batter,
            "side": side,
            "inn": inn,
            "tb": tb,
            "outs": outs,
            "balls": balls,
            "strikes": strikes,
            "ptype": ptype,
            "call": call,
            "korbb": korbb,
            "game": game,
            "pa": pa,
            "pitchof": pitchof,
            "time": f"{14 + (n // 25):02d}:{(n * 7) % 60:02d}:{(n * 13) % 60:02d}.00",
        }
        if bip:
            kwargs.update(
                hit=bip["hit"],
                result=bip["result"],
                outs_on=bip["outs_on"],
                runs=bip["runs"],
                ev=bip["ev"],
                la=bip["la"],
                dist=bip["dist"],
                direction=bip["direction"],
                bearing=bip["bearing"],
            )
            bip_by_hand[side] += 1
            if bip["result"] == "Out":
                outs = min(outs + 1, 3)
        if korbb == "Strikeout":
            kwargs["outs_on"] = 1
            outs = min(outs + 1, 3)
        if korbb == "Walk":
            kwargs["result"] = "Walk"
            kwargs["outs_on"] = 0
        rows.append(pitch(**kwargs))
        type_counts[ptype] += 1
        if strikes >= 2:
            two_strike += 1
        balls, strikes, ended = _advance_count(balls, strikes, call, korbb)
        if ended:
            pa += 1
            pitchof = 1
            batter_i += 1
            balls = 0
            strikes = 0
            if outs >= 3:
                outs = 0
                inn += 1
                pa = 1
        else:
            pitchof += 1
        n += 1
    return rows


def build_bullpen(profile: dict, *, date: str, game: str, n_live: int = 55) -> list[dict]:
    rows: list[dict] = []
    n = 1
    type_counts = {name: 0 for name in profile["arsenal"]}
    # Warmup: mostly FB, still noisy enough for release / location panels.
    for i in range(10):
        ptype = "Fastball" if i < 7 else _pick_type(profile["arsenal"], type_counts)
        m = _sample_metrics(profile, ptype)
        m["pz"] = _gauss(2.4, 1.15, 2)
        m["px"] = _gauss(0.0, 1.05, 2)
        call = RNG.choice(["StrikeCalled", "BallCalled", "StrikeSwinging", "FoulBallNotFieldable"])
        rows.append(
            pitch(
                n=n,
                date=date,
                profile=profile,
                ptype=ptype,
                call=call,
                metrics=m,
                game=game,
                balls=0,
                strikes=min(i % 3, 2),
                pa=1,
                pitchof=i + 1,
                practice="Pitching",
                session="Warmup",
                time=f"10:{i:02d}:00.00",
            )
        )
        type_counts[ptype] += 1
        n += 1
    # Live competitive pens — fill every pitch type past Stuff+/heatmap floors.
    for i in range(n_live):
        ptype = _pick_type(profile["arsenal"], type_counts)
        m = _sample_metrics(profile, ptype)
        call = RNG.choices(
            ["StrikeCalled", "BallCalled", "StrikeSwinging", "FoulBallNotFieldable"],
            weights=[0.30, 0.28, 0.22, 0.20],
            k=1,
        )[0]
        rows.append(
            pitch(
                n=n,
                date=date,
                profile=profile,
                balls=i % 4,
                strikes=min(i % 3, 2),
                ptype=ptype,
                call=call,
                metrics=m,
                game=game,
                pa=1,
                pitchof=i + 1,
                practice="Pitching",
                session="Live",
                time=f"10:{15 + i // 2:02d}:{(i * 11) % 60:02d}.00",
            )
        )
        type_counts[ptype] += 1
        n += 1
    return rows


def main() -> None:
    RNG.seed(20260320)
    write_csv(
        OUT / "demo_game_rodriguez.csv",
        GAME_COLS,
        build_game(RODRIGUEZ, date="2026-03-20", game="DEMO-GAME-001", n_pitches=110, tb="Top"),
    )
    RNG.seed(20260321)
    write_csv(
        OUT / "demo_bullpen_sanchez.csv",
        BP_COLS,
        build_bullpen(SANCHEZ, date="2026-03-21", game="DEMO-BP-001", n_live=55),
    )
    RNG.seed(20260322)
    write_csv(
        OUT / "demo_game_sanchez.csv",
        GAME_COLS,
        build_game(SANCHEZ, date="2026-03-22", game="DEMO-GAME-002", n_pitches=100, tb="Bottom"),
    )


if __name__ == "__main__":
    main()
