"""Produce only the reviewed Phase 2 aggregates from a local SportsNerd snapshot."""
import argparse
import json
import sys
from datetime import date
from pathlib import Path


def extract(engine, snapshot):
    sys.path.insert(0, str(engine.resolve()))
    from analytics_engine import Analytics, open_database
    from nationwide import season_loaded
    from reports import record_for, score

    cutoff = date(2026, 7, 1)
    data = {"cutoff": cutoff.isoformat()}

    def analytics(sport):
        db = open_database(snapshot / (sport + ".sqlite"))
        db.execute("ATTACH DATABASE ? AS teamdb",
                   ((snapshot / "teams.sqlite").resolve().as_uri() + "?mode=ro",))
        return Analytics(db, sport, cutoff)

    football, basketball = analytics("football"), analytics("basketball")
    try:
        assert football.membership(194, 2025)["name"] == "Ohio State"
        assert football.membership(130, 2025)["name"] == "Michigan"
        assert basketball.membership(72, 2026)["name"] == "Duke"

        def regular(engine, team, first, last, finale, exceptions=None):
            hist = engine.history(team)
            seasons = {}
            for year in range(first, last + 1):
                regular_games = [p for p in hist[year] if p.game.season_type == "regular"]
                marker = [p for p in regular_games if p.opponent.id == finale
                          and (engine.sport == "football" or p.game.neutral == 0)]
                if year in (exceptions or {}):
                    if marker:
                        raise ValueError(f"Unexpected played finale in {year}")
                    end = exceptions[year]
                else:
                    if not marker:
                        raise ValueError(f"No verified finale in {year}")
                    end = marker[-1].game.start.date()
                games = [p for p in regular_games if p.game.start.date() <= end]
                rows = [r for r in engine.schedule(team, year) if r["season_type"] == "regular"
                        and date.fromisoformat(r["start"][:10]) <= end]
                unresolved = sum(engine.game_status(r) not in ("final", "canceled") for r in rows)
                if not season_loaded(engine.db, engine.sport, year) or unresolved:
                    print(f"Schedule gaps through selected {year} finale: {unresolved}", file=sys.stderr)
                seasons[year] = (games, len(rows), unresolved, end.isoformat())
            return seasons

        ohio = regular(football, 194, 2006, 2025, 130, {2020: date(2020, 12, 12)})
        duke = regular(basketball, 72, 2006, 2026, 200)

        def records(seasons, team):
            return [{"season": year, "record": record_for(games, team),
                     "checkpoint": record_for(games[:9], team) if len(games) >= 9 else None,
                     "unresolved": unresolved, "finale": end}
                    for year, (games, _, unresolved, end) in seasons.items()]

        data["ohio_state"] = records(ohio, 194)
        data["duke"] = records(duke, 72)
        data["rivalry"] = [{"season": year, "score": score(g, 194)}
                           for year, (games, *_rest) in ohio.items()
                           for g in games if g.opponent.id == 130]
        year = 2025
        closing = date.fromisoformat(ohio[year][3])
        mich = [p for p in football.history(130, year)[year]
                if p.game.season_type == "regular" and p.game.start.date() <= closing]
        groups = [ohio[year][0], mich]
        shared = set.intersection(*[{p.opponent.id for p in games if p.opponent.id} for games in groups]) - {130, 194}
        data["common"] = {"season": year, "opponents": len(shared),
                          "records": [record_for([p for p in games if p.opponent.id in shared], team)
                                      for games, team in zip(groups, (194, 130))]}
        sample = []
        games = duke[2026][0]
        stats = basketball.metric_observations(72, 2026, games, ("field_goal_pct", "free_throw_pct"))
        for game, row in zip(games, stats, strict=True):
            fga = row.get("fieldGoals.attempted")
            fta = row.get("freeThrows.attempted")
            if type(fga) in (float, int) and type(fta) in (float, int) and fga > 0 and fta >= 0 and len(sample) < 2:
                sample.append({"opponent": game.opponent.name, "date": game.game.start.date().isoformat(),
                               "points": score(game, 72)[0], "fga": int(fga), "fta": int(fta)})
        if len(sample) != 2 or len(data["rivalry"]) != 19:
            raise ValueError("Reviewed coverage changed. Check the private snapshot and editorial scope.")
        data["shooting_examples"] = sample
        return data
    finally:
        football.db.close()
        basketball.db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(extract(args.engine, args.snapshot), indent=2, ensure_ascii=True))
