"""Render reviewed SportsNerd content to static HTML with no external dependencies."""
import argparse
from datetime import date
import json
import posixpath
from html import escape
from pathlib import Path
from string import Template

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
PUBLIC = ROOT / "sportsnerd"
CONFIG = json.loads((SOURCE / "config.json").read_text(encoding="utf-8-sig"))
ORIGIN = CONFIG["origin"].rstrip("/")
BASE = CONFIG["base_path"]
COMPANY = CONFIG["company_origin"].rstrip("/")
STORE = CONFIG["app_store"]
ARTICLE = "insights/byu-basketball-8-1/"
FEATURES = ("season-comparisons", "matchups", "time-machine", "stats-lab")
LABELS = dict(zip(FEATURES, ("Season Comparisons", "Matchups", "Time Machine", "Stats Lab")))
NAV = (("", "Overview"), ("college-football/", "Football"), ("college-basketball/", "Basketball"),
       ("insights/", "Insights"), ("features/", "Features"))
ICON = "assets/icon.png?v=build22"


def url(route):
    return ORIGIN + BASE + route


def relative(current, target):
    path = posixpath.relpath(BASE + target.split("?")[0], start=BASE + current)
    if target.endswith("/"):
        path += "/"
    elif "?" in target:
        path += "?" + target.split("?", 1)[1]
    return path if target else (path if path.endswith("/") else path + "/")


def link(current, target, label):
    return f'<a href="{escape(relative(current, target))}">{escape(label)}</a>'


def section(title, text):
    return f"<section><h2>{escape(title)}</h2><p>{text}</p></section>"


def grouped(*sections):
    return '<div class="research-grid">' + "".join(sections) + "</div>"


def feature(slug):
    return f"features/{slug}/"


def related(route, links):
    items = "".join(f"<li>{link(route, target, label)}</li>" for target, label in links)
    return f'<section class="research-aside"><h2>Related research</h2><ul>{items}</ul></section>'


def navigation(route):
    links = []
    for target, label in NAV:
        current = ' aria-current="page"' if route == target else (
            ' aria-current="location"' if target and route.startswith(target) else "")
        links.append(f'<a href="{relative(route,target)}"{current}>{label}</a>')
    return (f'<div class="sn-secondary"><div class="sn-secondary-inner">'
            f'<a class="sn-identity" href="{relative(route,"")}"><img src="{relative(route,ICON)}" alt="" width="30" height="30">SportsNerd</a>'
            '<nav aria-label="SportsNerd navigation">' + "".join(links) + "</nav></div></div>")


def breadcrumbs(route, trail):
    trail = [("", "SportsNerd"), *trail]
    items = [f"<li>{link(route, target, label)}</li>" for target,label in trail[:-1]]
    items.append(f'<li aria-current="page">{escape(trail[-1][1])}</li>')
    schema = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i,"name":label,"item":url(target)}
        for i,(target,label) in enumerate(trail,1)]}
    return '<nav class="research-breadcrumb" aria-label="Breadcrumb"><ol>'+"".join(items)+"</ol></nav>", schema


def image(route, file, alt, width, height, caption):
    return (f'<figure><img src="{relative(route,"assets/"+file)}" alt="{escape(alt)}"'
            f' width="{width}" height="{height}" decoding="async"><figcaption>{escape(caption)}</figcaption></figure>')


def template(name, **values):
    return Template((SOURCE / (name+".html")).read_text(encoding="utf-8-sig")).substitute(values)


def page(route, heading, description, trail, content, social="launch-social.jpg", article=None,
         app=None, script=None, call_to_action="Follow your favorite college teams, explore past seasons and see what happened after similar starts."):
    crumbs, crumb_schema = breadcrumbs(route, trail)
    title = heading + " | SportsNerd"
    schemas = [s for s in (crumb_schema, article, app) if s]
    schema_html = "\n".join('<script type="application/ld+json">'+json.dumps(s,ensure_ascii=False)+"</script>" for s in schemas)
    script_tag = f'\n<script defer src="{relative(route, script)}"></script>' if script else ""
    social_meta = '<meta property="og:image:alt" content="SportsNerd app icon beside My Teams and a historical season comparison">' if social == "launch-social.jpg" else '<meta property="og:image:alt" content="SportsNerd Time Machine showing historical final records and matching season trajectories">'
    legal = " ".join(link(route, target+"/", label) for target,label in
                     (("privacy","Privacy Policy"),("terms","Terms of Use"),("support","Support")))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<link rel="canonical" href="{url(route)}">
<meta property="og:type" content="{'article' if article else 'website'}">
<meta property="og:site_name" content="SportsNerd">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{url(route)}">
<meta property="og:image" content="{url('assets/'+social)}">
{social_meta}
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{relative(route,ICON)}">
<link rel="stylesheet" href="/storekeeper/assets/pages.css">
<link rel="stylesheet" href="/css/seo-refresh.css">
<link rel="stylesheet" href="{relative(route,'assets/research.css')}">
{schema_html}{script_tag}
</head>
<body class="product-preview">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><a class="brand" href="{COMPANY}/"><img class="company-wordmark" src="/assets/brand/wordmark.png" width="576" height="144" alt="Southeast Adventures"></a><nav aria-label="Company navigation"><a href="{COMPANY}/#apps">Our Apps</a><a href="{relative(route,'support/')}">SportsNerd Support</a></nav></header>
{navigation(route)}
<main id="main" class="research-main">
{crumbs}
{content}
<section class="research-aside"><h2>Go beyond the scoreboard.</h2><p>{escape(call_to_action)}</p><a class="store-badge" href="{STORE}"><img src="/assets/icons/download-on-the-app-store.svg" width="150" height="50" alt="Download SportsNerd on the App Store"></a></section>
</main>
<footer class="site-footer"><p>SportsNerd by <a href="{COMPANY}/">Southeast Adventures</a></p><nav aria-label="Legal and support">{legal}</nav></footer>
</body>
</html>
"""


def landing(route, title, intro, label, body, links, media=""):
    return template("landing",label=escape(label),heading=escape(title),intro=escape(intro),
                    media=media,body=body,related=related(route,links))


def pages():
    data = {}
    for route, title, intro, first, second, links in (
        ("college-football/", "College Football Stats and Research",
         "Compare college football seasons at equivalent checkpoints and put a team’s record in context.",
         ("Week or game count?", "Use the same football week to compare calendar progress. Switch to completed games when byes leave teams with different numbers of games."),
         ("Follow a matchup across seasons", "Look at the head-to-head series, then compare results against shared opponents. Keep home, away and neutral sites in view."),
         ((OHIO,"Ohio State football records"),(RIVALRY,"Michigan vs. Ohio State rivalry"),(feature("season-comparisons"),"Season comparisons"))),
        ("college-basketball/", "College Basketball Stats and Research",
         "Explore men’s college basketball starts, historical seasons and player performance with clear comparisons.",
         ("Compare starts by completed games", "Use game count rather than calendar weeks. Nine games compares the same amount of basketball even when teams played on different dates."),
         ("Read efficiency alongside volume", "Check the stat, the sample and the qualifying group. A total and an efficiency rate answer different questions."),
         ((DUKE,"Duke basketball records"),(CALCULATOR,"True shooting percentage calculator"),(ARTICLE,"BYU after an 8–1 start"),(feature("stats-lab"),"Stats Lab"))),
    ):
        data[route] = page(route,title,intro,[(route,title)],landing(route,title,intro,"Sport research",
            grouped(section(*first),section(*second)),links))
    route = "insights/"
    title = "College Sports Research and Insights"
    intro = "Original historical research with a clear question, a stated comparison group and an explanation of what the data can support."
    data[route] = page(route,title,intro,[(route,"Insights")],landing(route,title,intro,"SportsNerd Insights",
        grouped(section("BYU Basketball: What Happens After an 8–1 Start?", "Four comparable BYU seasons finished with 23 to 30 wins. "+link(route,ARTICLE,"Read the BYU research")),
                section("How to read our research", "Look for the number of eligible seasons, the matching rule and confirmed final records. A historical sample describes those seasons and does not forecast the next one.")),
        (("college-basketball/","Basketball research"),("college-football/","Football research"))))
    route = "features/"
    title = "SportsNerd Features"
    intro = "Choose a tool based on the question you want to answer about a team, season or matchup."
    descriptions = (
        "Compare season progress at equal checkpoints.",
        "See head-to-head history and shared opponents.",
        "Find seasons that started with the same record.",
        "Explore team and player stats and rankings.",
    )
    data[route] = page(route,title,intro,[(route,"Features")],landing(route,title,intro,"Research tools",
        grouped(*(section(LABELS[key], desc+" "+link(route,feature(key),"Explore "+LABELS[key])) for key,desc in zip(FEATURES,descriptions))),
        (("college-football/","Football"),("college-basketball/","Basketball"),("insights/","Insights"))))
    features = {
        "season-comparisons": ("Compare season progress through the same number of completed games, or the same football week.",
            "Compare a team after seven games across several seasons. Cumulative wins show when the paths diverged. A football week can include a bye, so compare by games when equal opportunities matter.",
            "trends.jpg","SportsNerd season comparison with cumulative wins and a results heat map"),
        "matchups": ("Put a college sports matchup in context with previous meetings and common opponents.",
            "Check where previous games were played and when they took place. Then compare results against shared opponents within a season. Different venues and schedules help explain why similar results can carry different context.",
            "matchups.jpg","SportsNerd head-to-head football history for Georgia and Texas"),
        "time-machine": ("Find historical seasons with the same record at an equivalent checkpoint and see how they finished.",
            "Select a completed-game checkpoint, then look at each matching season’s path and confirmed final record. For BYU men’s basketball, use the 8–1 research to see the method and its limits.",
            "time-machine.jpg","SportsNerd Time Machine with past seasons and matching trajectories"),
        "stats-lab": ("Explore college team and player statistics, rankings and interactive comparisons.",
            "Use a scatterplot to compare two metrics. Read the qualification criteria and the sample, then inspect a selected player. A chart shows the comparison group and can differ when a sport or scope changes.",
            "stats-lab.jpg","SportsNerd Stats Lab player rankings with a scatterplot"),
    }
    for key,(intro,example,file,alt) in features.items():
        route = feature(key)
        heading = LABELS[key]
        data[route] = page(route,heading,intro,[("features/","Features"),(route,heading)],
            landing(route,heading,intro,"SportsNerd feature",grouped(section("Try this comparison",example),
                section("Availability","Pro includes historical comparisons and advanced research. Full current-season schedules and scores remain free.")),
                ((ARTICLE,"BYU after an 8–1 start"),("features/","All features")),
                image(route,file,alt,480,1044,heading)))
    data[ARTICLE] = byu_article()
    data.update(phase2_pages())
    return data


def byu_article():
    route = ARTICLE
    title = "BYU Basketball: What Happens After an 8–1 Start?"
    intro = "Four prior BYU men’s basketball teams started 8–1 through nine completed games. They finished between 23 and 30 wins, and three finished with 23 or 24."
    results = (("2009–10",30,6),("2021–22",24,11),("2023–24",23,11),("2025–26",23,12))
    post_checkpoint = [(label, f"{wins}–{losses}", f"{wins-8}–{losses-1}")
                       for label, wins, losses in results]
    recap = " ".join(f"The {label} team went {remaining} after game nine and finished {final}."
                     for label, final, remaining in post_checkpoint)
    bars = "".join(f'<li><strong>{label}</strong><span class="track" aria-hidden="true"><span class="bar" style="--wins:{wins}"></span></span><span>{wins} wins</span></li>' for label,wins,_ in results)
    rows = "".join(f'<tr><th scope="row">{label}</th><td>8–1</td><td>{remaining}</td><td>{final}</td></tr>' for label,final,remaining in post_checkpoint)
    chart = f'<figure class="research-chart"><figcaption><strong>Final wins after an 8–1 start</strong> · Bars use a 0–30 win scale</figcaption><ol>{bars}</ol></figure>'
    table = f'<table class="research-table"><caption>Records for the four matched seasons</caption><thead><tr><th scope="col">Season</th><th scope="col">Through 9</th><th scope="col">After game 9</th><th scope="col">Final</th></tr></thead><tbody>{rows}</tbody></table>'
    updated = "2026-12-07"
    published = CONFIG["byu_8_1_published_on"]
    modified = max(updated, date.fromisoformat(published).isoformat()) if published else updated
    displayed = date.fromisoformat(published or updated)
    date_label = f"{displayed:%B} {displayed.day}, {displayed.year}"
    schema = {"@context":"https://schema.org","@type":"Article","headline":title,"description":intro,
              "dateCreated":updated,"dateModified":modified,"mainEntityOfPage":url(route),
              "image":url("assets/time-machine.jpg"),
              "author":{"@type":"Organization","name":"SportsNerd","url":url("")},
              "publisher":{"@type":"Organization","name":"Southeast Adventures LLC","url":COMPANY+"/"}}
    if published:
        schema["datePublished"] = displayed.isoformat()
    content = template("article",heading=escape(title),intro=escape(intro),date_value=displayed.isoformat(),
        date_label=date_label,date_prefix="Published" if published else "Updated",chart=chart,table=table,
        findings=section("What happened next?", recap + " These historical results describe four teams and do not predict a future finish."),
        coverage=section("Historical coverage", "The snapshot contained 21 prior BYU men’s seasons with at least nine completed games, from 2005–06 through 2025–26. All four 8–1 matches had verified final records. Eligibility required reaching game nine. A final record additionally required confirmed season closure."),
        method=section("Methodology", "SportsNerd ordered observed regular-season and postseason results by game start and game ID, then matched exactly eight wins and one loss after nine completed games. Canceled and unfinished fixtures do not count as completed games. The 2021–22 Portland fixture is treated as canceled, consistent with the <a href=\"https://portlandpilots.com/sports/mens-basketball/schedule/2021-22\">official Portland schedule</a>. Final records include postseason games in the verified record. The cutoff was December 6, 2026 (UTC)."),
        attribution=section("Data source", "Data provided by <a href=\"https://collegebasketballdata.com/\">CollegeBasketballData.com</a>. SportsNerd calculated the checkpoint matches and final records from its private historical snapshot."),
        related=related(route,((feature("time-machine"),"How Time Machine works"),("college-basketball/","College basketball research"))))
    return page(route,title,intro,[("insights/","Insights"),(route,title)],content,"time-machine.jpg",schema)


OHIO = "college-football/teams/ohio-state/"
DUKE = "college-basketball/teams/duke/"
RIVALRY = "college-football/rivalries/michigan-vs-ohio-state/"
CALCULATOR = "college-basketball/calculators/true-shooting-percentage/"
VACATED = "https://ohiostatebuckeyes.com/sports/2018/7/2/2010-football-season"
SERIES = "https://ohiostatebuckeyes.com/sports/football/opponent-history/university-of-michigan/12"
DUKE_FINALE = "https://goduke.com/news/2026/3/8/mens-basketball-no-1-duke-defeats-no-17-north-carolina-76-61-on-senior-night"


def phase2_data():
    return json.loads((SOURCE / "phase2-results.json").read_text(encoding="utf-8-sig"))


def season_name(year, sport):
    return str(year) if sport == "football" else f"{year-1}–{year % 100:02d}"


def record_label(record):
    return "–".join(map(str, record if record[2] else record[:2]))


def pct(record):
    wins, losses, ties = record
    return (wins + ties / 2) / (wins + losses + ties)


def table_html(caption, headers, rows):
    header = "".join(f'<th scope="col">{escape(label)}</th>' for label in headers)
    body = []
    for first, *cells in rows:
        body.append(f'<tr><th scope="row">{escape(str(first))}</th>'
                    + "".join(f"<td>{escape(str(value))}</td>" for value in cells) + "</tr>")
    return (f'<div class="research-table-wrap" role="region" aria-label="{escape(caption)}" tabindex="0">'
            f'<table class="research-table"><caption>{escape(caption)}</caption>'
            f'<thead><tr>{header}</tr></thead><tbody>{"".join(body)}</tbody></table></div>')


def comparison_chart(title, scale, rows):
    bars = []
    for label, value, maximum, display, style in rows:
        bars.append(f'<li><strong>{escape(label)}</strong><span class="track" aria-hidden="true">'
                    f'<span class="{("bar phase2-bar " + style).rstrip()}" style="--bar-size:{100*value/maximum:.4f}%"></span>'
                    f'</span><span>{escape(display)}</span></li>')
    return (f'<figure class="research-chart"><figcaption><strong>{escape(title)}</strong> · {escape(scale)}'
            f'</figcaption><ol>{"".join(bars)}</ol></figure>')


def phase2_schema(kind, route, heading, summary):
    common = {"@context":"https://schema.org","@type":kind,"name":heading,"description":summary,"url":url(route)}
    if kind == "Article":
        common.update(headline=heading,mainEntityOfPage=url(route),
            author={"@type":"Organization","name":"SportsNerd","url":url("")},
            publisher={"@type":"Organization","name":"Southeast Adventures LLC","url":COMPANY+"/"})
    else:
        common.update(applicationCategory="SportsApplication",operatingSystem="Any",
                      offers={"@type":"Offer","price":"0","priceCurrency":"USD"})
    return common


def attribution(sport):
    provider = "CollegeFootballData" if sport == "football" else "CollegeBasketballData"
    return f'Data provided by <a href="https://{provider.lower()}.com/">{provider}.com</a>. '


def team_page(route, team, sport, seasons):
    football = sport == "football"
    sport_label = "College football" if football else "Men’s college basketball"
    heading = f"{team} {'Football' if football else 'Men’s Basketball'} Records and History"
    first, last = (season_name(seasons[i]["season"],sport) for i in (0,-1))
    summary = f"Explore {team} season-by-season results from {first} through {last}, with winning percentages and comparisons after nine completed regular-season games."
    latest = seasons[-1]
    excluded = [r for r in seasons if r["unresolved"]]
    eligible = [r for r in seasons if not r["unresolved"] and r["checkpoint"] is not None
                and sum(r["record"]) > sum(r["checkpoint"])]
    perfect = [r for r in eligible if r["checkpoint"] == [9, 0, 0]]
    others = [r for r in eligible if r["checkpoint"] != [9, 0, 0]]

    def average_after_checkpoint(group):
        records = [tuple(total - start for total, start in zip(r["record"], r["checkpoint"]))
                   for r in group]
        return sum(map(pct, records)) / len(records)

    perfect_mean = average_after_checkpoint(perfect)
    other_mean = average_after_checkpoint(others)
    strongest = max(pct(r["record"]) for r in eligible)
    best = ", ".join(season_name(r["season"], sport) for r in eligible if pct(r["record"]) == strongest)
    leader = (f"{team} finished {last} at {record_label(latest['record'])}, "
              f"a {pct(latest['record']):.1%} winning percentage. "
              f"The best winning percentage among seasons eligible for the nine-game comparison "
              f"was {strongest:.1%}, in {best}.")
    compare = (f"{len(perfect)} of {len(eligible)} eligible seasons started 9–0. "
               f"From game 10 through the regular-season finale, those {len(perfect)} teams averaged "
               f"a {perfect_mean:.1%} winning percentage, versus {other_mean:.1%} across the "
               f"{len(others)} seasons with other starts. Each season has equal weight. "
               "Eligibility requires at least ten completed games and no unresolved listings.")
    if excluded:
        names = ", ".join(season_name(r["season"], sport) for r in excluded)
        compare += (f" The {len(excluded)} seasons with unresolved listings ({names}) are excluded from both groups. "
                    "Their observed records remain in the table.")
    if football:
        compare += (" Ohio State’s abbreviated 5–0 season in 2020 is shown separately from full-length "
                    "undefeated seasons and did not reach game nine.")
    compare += " These historical results do not predict future results."

    def abbreviated(row):
        return football and row["season"] == 2020

    chart = comparison_chart("Winning percentage in the last six covered seasons", "0–100% scale",
        [(season_name(r["season"], sport) + (" (5 games)" if abbreviated(r) else ""),
          pct(r["record"]), 1, f"{pct(r['record']):.1%}", "") for r in seasons[-6:]])
    rows = [(season_name(r["season"], sport), record_label(r["record"]), f"{pct(r['record']):.1%}",
             record_label(r["checkpoint"]) if r["checkpoint"] else "Fewer than 9 games",
             "Abbreviated (5 games)" if abbreviated(r) else
             "Wins vacated" if football and r["season"] == 2010 else
             f"{r['unresolved']} unresolved" if r["unresolved"] else "—") for r in reversed(seasons)]
    exclusions = ("conference championship games, bowls and playoffs" if football else
                  "conference tournaments and the national postseason")
    coverage = (f"The table shows {len(seasons)} observed {team} "
                f"{'football' if football else 'men’s basketball'} regular seasons from {first} through {last}. "
                f"Records exclude {exclusions}.")
    if football:
        details = (f'The annual Michigan finale sets each season boundary. The 2020 meeting was canceled and Ohio State played five games. '
                   f'Ohio State’s 2010 on-field 11–1 includes 11 wins later vacated. Its official record is 0–1. '
                   f'<a href="{VACATED}">Ohio State’s 2010 season record</a>.')
        links = ((RIVALRY,"Michigan vs. Ohio State rivalry history"),(feature("season-comparisons"),"Compare season progress"))
    else:
        details = (f'The last non-neutral North Carolina game sets the regular-season boundary. '
                   f'<a href="{DUKE_FINALE}">Duke’s 2025–26 finale recap</a> confirms the latest boundary and record. '
                   'The snapshot has unscored or unresolved listings in 2013–14, 2020–21 and 2021–22. '
                   'The table reports observed results, and the checkpoint for those seasons uses observed games.')
        links = ((CALCULATOR,"True shooting percentage calculator"),(feature("stats-lab"),"Explore Stats Lab"),(ARTICLE,"BYU’s comparable starts"))
    parent = "college-football/" if football else "college-basketball/"
    body = template("team",color="#a81632" if football else "#14379c",sport=sport_label,team=heading,
        summary=summary,analysis=section("Best seasons in this window",leader),
        comparisons=section("How the best starts compare",compare)+chart+
            table_html("Observed regular-season records",("Season","Record","Win %","Through game 9","Coverage note"),rows),
        coverage=section("Historical coverage",coverage),
        method=section("Methodology",attribution(sport)+details+" Winning percentage counts a tie as half a win. Cutoff July 1, 2026 UTC."),
        related=related(route,links),app_store="")
    return page(route,heading,summary,[(parent,sport_label),(route,team)],body,
        article=phase2_schema("Article",route,heading,summary),
        call_to_action="Open Trends to compare your team’s seasons at the same completed-game checkpoint.")


def rivalry_page(data):
    route = RIVALRY
    heading = "Michigan vs. Ohio State Football Rivalry History"
    games = data["rivalry"]
    awarded = [r for r in games if r["season"] != 2010]
    ohio = sum(a>b for a,b in (r["score"] for r in awarded))
    michigan = sum(a<b for a,b in (r["score"] for r in awarded))
    ties = len(awarded)-ohio-michigan
    intro = (f"Ohio State won {ohio} credited games and Michigan won {michigan} from 2006 through 2025. "
             f"The {len(games)} played games include Ohio State’s vacated 2010 win; {ties} ended in a tie.")
    spans = ([r for r in awarded if r["season"]<=2019],[r for r in awarded if r["season"]>=2021])
    def era(rows):
        outcomes = [a-b for a,b in (r["score"] for r in rows)]
        total = sum(sum(r["score"]) for r in rows)
        return sum(n>0 for n in outcomes),sum(n<0 for n in outcomes),sum(outcomes)/len(rows),total/len(rows)
    early,late = map(era,spans)
    eras = (f"In 2006–19, Ohio State earned {early[0]} credited wins to Michigan’s {early[1]} "
            f"and averaged a {early[2]:+.1f}-point margin. In 2021–25 Michigan won {late[1]} of {len(spans[1])}, "
            f"and Ohio State’s average margin fell to {late[2]:+.1f}. Average combined scoring went "
            f"from {early[3]:.1f} to {late[3]:.1f} points. The later sample is only five games.")
    chart = comparison_chart("Credited wins in the covered meetings","Bars use the 19 played games as the scale",
        [("Ohio State",ohio,len(games),f"{ohio} wins",""),("Michigan",michigan,len(games),f"{michigan} wins","michigan"),
         ("Vacated",1,len(games),"1 game","vacated")])
    rows = [(r["season"],*r["score"],("Ohio State win vacated" if r["season"]==2010 else
             "Ohio State" if r["score"][0]>r["score"][1] else "Michigan" if r["score"][1]>r["score"][0] else "Tie"))
            for r in reversed(games)]
    common = data["common"]
    shared = (f"In {common['season']}, the teams shared {common['opponents']} opponents before or at the rivalry finale. "
              f"Ohio State went {record_label(common['records'][0])} and Michigan went {record_label(common['records'][1])}. "
              "That split did not distinguish the teams by wins against shared opposition.")
    method = (attribution("football")+f'Coverage is the 2006–2025 regular-season window, not the full series. '
              f'<a href="{SERIES}">Ohio State’s series archive</a> confirms the 2020 cancellation. '
              f'The 37–7 result played in 2010 appears in the table for context, but the vacated win is excluded from the credited distribution '
              f'and era averages. <a href="{VACATED}">Ohio State’s 2010 record note</a>. '
              "Each scored meeting is counted once. The common-opponent sample matches team identities and excludes the rivalry game. Cutoff July 1, 2026 UTC.")
    body = template("rivalry",heading=heading,intro=intro,eras=section("When the series shifted",eras),
        chart=chart,results=table_html("Verified regular-season head-to-head scores",("Season","Ohio State","Michigan","Credited winner"),rows),
        common=section("Common opponents in 2025",shared),method=section("Coverage and methodology",method),
        related=related(route,((OHIO,"Ohio State football records"),(feature("matchups"),"How to compare matchups"))),app_store="")
    return page(route,heading,intro,[("college-football/","College football"),(route,"Michigan vs. Ohio State")],body,
        article=phase2_schema("Article",route,heading,intro),
        call_to_action="Open Matchups to compare the head-to-head history of your own teams and see how they performed against shared opponents.")


def calculator_page(data):
    route = CALCULATOR
    heading = "True Shooting Percentage Calculator"
    intro = "Calculate TS% from points, field-goal attempts and free-throw attempts. True shooting accounts for the different point values of shots."
    examples = data["shooting_examples"]
    def ts(row):
        return 100 * row["points"] / (2 * (row["fga"] + .44 * row["fta"]))
    values = [ts(row) for row in examples]
    example_text = (f"Duke scored {examples[1]['points']-examples[0]['points']} more points against {examples[1]['opponent']} than "
                    f"against {examples[0]['opponent']}, while its true shooting was {abs(values[1]-values[0]):.1f} "
                    f"percentage points {'higher' if values[1]>=values[0] else 'lower'}. "
                    "More points can come from more attempts, higher efficiency, or both.")
    rows = [(f"Duke vs. {r['opponent']}",r["points"],r["fga"],r["fta"],f"{ts(r):.1f}%") for r in examples]
    formula = ('<strong>TS% = 100 × points ÷ (2 × (FGA + 0.44 × FTA)).</strong> '
               'FGA includes two- and three-point attempts. FTA counts all free-throw attempts. '
               'For a group of games, sum the three inputs first instead of averaging individual game percentages. '
               '<a href="https://www.nba.com/stats/help/glossary">NBA stat glossary</a>.')
    limits = ("The 0.44 multiplier estimates the share of free throws that use a shooting opportunity. Exact possession counts vary "
              "with and-ones, technical free throws and trips of different lengths. TS% does not measure turnovers, playmaking or defense. "
              "It can exceed 100% in small samples, and is undefined when both attempt counts are zero.")
    body = template("calculator",heading=heading,intro=intro,formula=section("The true shooting formula",formula),
        examples=section("Two verified college basketball examples",example_text+" "+attribution("basketball")+
                         "Both examples are Duke team totals from the 2025–26 regular season. They are worked examples, not a league benchmark.")+
            table_html("Duke team box-score examples",("Game","PTS","FGA","FTA","TS%"),rows),
        limits=section("What true shooting can tell you",limits),
        related=related(route,((feature("stats-lab"),"Explore Stats Lab and its efficiency metrics"),(DUKE,"Duke basketball records"))),app_store="")
    return page(route,heading,intro,[("college-basketball/","College basketball"),(route,"True shooting calculator")],body,
        app=phase2_schema("WebApplication",route,heading,intro), script="assets/true-shooting.js",
        call_to_action="Open Stats Lab to compare team and player shooting statistics with an on-court sample and qualification context.")


def phase2_pages():
    stats = phase2_data()
    return {OHIO:team_page(OHIO,"Ohio State","football",stats["ohio_state"]),
            DUKE:team_page(DUKE,"Duke","basketball",stats["duke"]),
            RIVALRY:rivalry_page(stats),CALCULATOR:calculator_page(stats)}



def outputs():
    rendered = pages()
    files = {PUBLIC / route / "index.html": html for route,html in rendered.items()}
    overview = PUBLIC / "index.html"
    files[overview] = template("overview", canonical=url(""), app_store=STORE, nav=navigation(""))
    sitemap = ROOT / "sitemap.xml"
    content = sitemap.read_text(encoding="utf-8-sig")
    start,end = "  <!-- sportsnerd:research:start -->","  <!-- sportsnerd:research:end -->"
    if start in content:
        content = content[:content.index(start)] + content[content.index(end)+len(end)+1:]
    block = start + "\n" + "".join(f"  <url><loc>{url(route)}</loc></url>\n" for route in rendered) + end + "\n"
    files[sitemap] = content.replace("</urlset>",block+"</urlset>")
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    for path, content in outputs().items():
        if path.exists() and path.read_text(encoding="utf-8-sig") == content:
            continue
        if args.check:
            raise SystemExit(f"Generated page differs: {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(content,encoding="utf-8",newline="\n")


if __name__ == "__main__":
    main()
