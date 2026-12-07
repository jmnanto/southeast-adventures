"""Export only bounded season summaries from the private SportsNerd snapshot."""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

CUTOFF = date(2026, 7, 1)
SCOPES = Path(__file__).with_name("phase3a-scopes.json")


def basketball_final(game):
    """Resolve the reviewed fixture and leave other invalid finals unresolved."""
    points = game.home_points, game.away_points
    # Kansas Athletics: the November 13 local fixture ended Kansas 64, MSU 67.
    if ((game.season, game.start.isoformat(), game.home.name, game.away.name)
            == (2013, "2012-11-14T00:00:00+00:00", "Kansas", "Michigan State")
            and points == (0, 0)):
        return 64, 67
    if None in points or points[0] == points[1]:
        return None
    return points


def basketball_record(scores):
    return (sum(a > b for a, b in scores), sum(a < b for a, b in scores), 0)


def extract(engine, snapshot):
    sys.path.insert(0, str(engine.resolve()))
    from analytics_engine import Analytics, open_database
    from nationwide import season_loaded
    from reports import record_for, score

    data = {"cutoff": str(CUTOFF), "teams": {}, "rivalries": {}}
    scopes = json.loads(SCOPES.read_text(encoding="utf-8-sig"))
    for sport, teams in scopes.items():
        last = 2025 if sport == "football" else 2026
        db = open_database(snapshot / f"{sport}.sqlite")
        db.execute("ATTACH DATABASE ? AS teamdb",
                   ((snapshot / "teams.sqlite").resolve().as_uri() + "?mode=ro",))
        try:
            analytics = Analytics(db, sport, CUTOFF)
            for slug, scope in teams.items():
                team = scope["team"]
                if analytics.membership(team, last)["name"] != scope["name"]:
                    raise ValueError(f"Unexpected identity for {slug}")
                history = analytics.history(team)
                entries = data["teams"][slug] = []
                for year in range(2006, last + 1):
                    regular = [g for g in history[year] if g.game.season_type == "regular"]
                    end_day = scope.get("overrides", {}).get(str(year))
                    if "end_days" in scope:
                        end_day = scope["end_days"].split()[year - 2006]
                    boundary = (date.fromisoformat(f"{year}-{end_day}") if end_day else
                                next(g.game.start.date() for g in reversed(regular)
                                     if g.opponent.id in scope["finale"]))
                    selected = [g for g in regular if g.game.start.date() <= boundary]
                    if not selected or selected[-1].game.start.date() != boundary or not season_loaded(db, sport, year):
                        raise ValueError(f"Unverified regular-season boundary for {slug} {year}")
                    scheduled = [r for r in analytics.schedule(team, year) if r["season_type"] == "regular"
                                 and r["start"][:10] <= boundary.isoformat()]
                    checkpoint = 10 if sport == "football" else 20
                    unresolved = sum(analytics.game_status(row) not in ("final", "canceled") for row in scheduled)
                    if sport == "basketball":
                        scores = []
                        invalid = 0
                        for entry in selected:
                            game = entry.game
                            points = basketball_final(game)
                            if points is None:
                                invalid += 1
                            else:
                                scores.append(points if game.home.key == team else points[::-1])
                        unresolved += invalid
                        record = basketball_record(scores)
                        checkpoint_wins = (basketball_record(scores[:checkpoint])[0]
                                           if not invalid and len(scores) >= checkpoint else None)
                    else:
                        record = record_for(selected, team)
                        checkpoint_wins = (record_for(selected[:checkpoint], team)[0]
                                           if len(selected) >= checkpoint else None)
                    entries.append({
                        "year": year, "record": record, "open": unresolved,
                        "note": scope.get("notes", {}).get(str(year), ""),
                        **({"partial": True} if year in scope.get("partial_years", []) else {}),
                        f"wins_at_{checkpoint}": checkpoint_wins,
                    })
            slug, team, opponent = (("red-river", 251, 201) if sport == "football" else ("duke-unc", 72, 200))
            if [analytics.membership(t, last)["name"] for t in (team, opponent)] != (
                    ["Texas", "Oklahoma"] if sport == "football" else ["Duke", "North Carolina"]):
                raise ValueError(f"Unexpected identity for {slug}")
            rivalry = data["rivalries"][slug] = []
            history = analytics.history(team)
            for year in range(2006, last + 1):
                games = [g for g in history[year] if g.opponent.id == opponent
                         and g.game.season_type == "regular"
                         and (g.game.start.month == 10 if sport == "football" else not g.game.neutral)]
                expected = 1 if sport == "football" else 2
                if len(games) != expected or not season_loaded(db, sport, year):
                    raise ValueError(f"Incomplete rivalry coverage for {slug} {year}")
                if sport == "basketball":
                    points = [basketball_final(entry.game) for entry in games]
                    if None in points:
                        raise ValueError(f"Unresolved rivalry final for {slug} {year}")
                    scores = [pair if entry.game.home.key == team else pair[::-1]
                              for entry, pair in zip(games, points, strict=True)]
                    record = basketball_record(scores)
                else:
                    scores = [score(game, team) for game in games]
                    record = record_for(games, team)
                rivalry.append({"year": year, "record": record,
                                "close": sum(abs(a-b) <= (8 if sport == "football" else 5) for a,b in scores),
                                "margin": sum(a-b for a,b in scores),
                                "road_wins": sum((a > b and game.game.home.id != team) or
                                                 (b > a and game.game.home.id == team)
                                                 for game,(a,b) in zip(games, scores, strict=True))
                                             if sport == "basketball" else None,
                                "score": scores[0] if sport == "football" else None})
        finally:
            db.close()
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(extract(args.engine, args.snapshot), indent=2))
