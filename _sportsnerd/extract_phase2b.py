"""Export the bounded, reviewed Phase 2B aggregates using the private analytics engine."""
import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CUTOFF = date(2026, 7, 1)


def extract(engine, snapshot):
    sys.path.insert(0, str(engine.resolve()))
    from analytics_engine import Analytics, open_database
    from nationwide import season_loaded
    from reports import record_for, score

    scopes = json.loads((ROOT / "phase2b-scopes.json").read_text(encoding="utf-8-sig"))
    data = {"cutoff": str(CUTOFF), "teams": {}, "rivalries": {}}
    histories = {}
    for sport in ("football", "basketball"):
        db = open_database(snapshot / (sport + ".sqlite"))
        db.execute("ATTACH DATABASE ? AS teamdb",
                   ((snapshot / "teams.sqlite").resolve().as_uri() + "?mode=ro",))
        try:
            analytics = Analytics(db, sport, CUTOFF)
            last = 2025 if sport == "football" else 2026
            for slug, spec in scopes[sport].items():
                team = spec["team"]
                if analytics.membership(team, last)["name"] != spec["name"]:
                    raise ValueError(f"Unexpected source identity for {slug}")
                history = analytics.history(team)
                histories[slug] = {}
                output = data["teams"][slug] = []
                for year in range(2006, last + 1):
                    regular = [g for g in history[year] if g.game.season_type == "regular"]
                    if str(year) in spec.get("overrides", {}):
                        end = date.fromisoformat(f'{year}-{spec["overrides"][str(year)]}')
                    elif "end_days" in spec:
                        end = date.fromisoformat(f'{year}-{spec["end_days"].split()[year-2006]}')
                    elif "finale_opponent" in spec:
                        end = next(g.game.start.date() for g in reversed(regular)
                                   if g.opponent.id == spec["finale_opponent"])
                    else:
                        end = (date(year, 3, 1) - timedelta(days=1) if spec["default_end"] == "02-29"
                               else date.fromisoformat(f'{year}-{spec["default_end"]}'))
                    selected = [g for g in regular if g.game.start.date() <= end]
                    if not selected or not season_loaded(db, sport, year):
                        raise ValueError(f"Missing season coverage for {slug} in {year}")
                    histories[slug][year] = selected
                    scheduled = [r for r in analytics.schedule(team, year) if r["season_type"] == "regular"
                                 and r["start"][:10] <= end.isoformat()]
                    pairs = [score(g, team) for g in selected]
                    entry = {"year": year, "record": record_for(selected, team),
                             "open": sum(analytics.game_status(r) not in ("final", "canceled") for r in scheduled),
                             "note": spec.get("notes", {}).get(str(year), "")}
                    if year in spec.get("partial_years", []):
                        entry["partial"] = True
                    metrics = spec.get("metrics", [])
                    if "wins_at_15" in metrics:
                        entry["wins_at_15"] = record_for(selected[:15], team)[0] if len(selected) >= 15 else None
                    if "margin" in metrics:
                        entry["margin"] = sum(a-b for a,b in pairs)
                    if "checkpoints" in metrics:
                        entry["checkpoints"] = [record_for(selected[:n],team) if len(selected)>=n else None
                                                for n in (5,10,15,20)]
                    if "margin_at_20" in metrics:
                        entry["margin_at_20"] = sum(a-b for a,b in pairs[:20]) if len(pairs)>=20 else None
                    output.append(entry)
        finally:
            db.close()
    for slug, spec in scopes["rivalries"].items():
        team = scopes["football"][spec["team_series"]]["team"]
        data["rivalries"][slug] = [
            {"year": year, "score": score(game, team)}
            for year,games in histories[spec["team_series"]].items()
            for game in games if game.opponent.id == spec["opponent"]]
    db = open_database(snapshot / "basketball.sqlite")
    db.execute("ATTACH DATABASE ? AS teamdb", ((snapshot / "teams.sqlite").resolve().as_uri() + "?mode=ro",))
    try:
        analytics = Analytics(db, "basketball", CUTOFF)
        games = analytics.history(72, 2026)[2026][:2]
        stats = analytics.metric_observations(72, 2026, games, ("effective_field_goal_pct",))
        examples = []
        for game, row in zip(games, stats, strict=True):
            fg, attempts, three = (row[k] for k in ("fieldGoals.made", "fieldGoals.attempted", "threePointFieldGoals.made"))
            if not 0 <= three <= fg <= attempts or attempts == 0:
                raise ValueError("Invalid shooting example")
            examples.append({"opponent": game.opponent.name, "fgm": int(fg), "fga": int(attempts), "three": int(three)})
        data["efg_examples"] = examples
    finally:
        db.close()
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(extract(args.engine, args.snapshot), indent=2, ensure_ascii=True))
