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


def page(route, heading, description, trail, content, social="launch-social.jpg", article=None):
    crumbs, crumb_schema = breadcrumbs(route, trail)
    title = heading + " | SportsNerd"
    schemas = [crumb_schema] + ([article] if article else [])
    schema_html = "\n".join('<script type="application/ld+json">'+json.dumps(s,ensure_ascii=False)+"</script>" for s in schemas)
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
{schema_html}
</head>
<body class="product-preview">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><a class="brand" href="{COMPANY}/"><img class="company-wordmark" src="/assets/brand/wordmark.png" width="576" height="144" alt="Southeast Adventures"></a><nav aria-label="Company navigation"><a href="{COMPANY}/#apps">Our Apps</a><a href="{relative(route,'support/')}">SportsNerd Support</a></nav></header>
{navigation(route)}
<main id="main" class="research-main">
{crumbs}
{content}
<section class="research-aside"><h2>Go beyond the scoreboard.</h2><p>Follow your favorite college teams, explore past seasons and see what happened after similar starts.</p><a class="store-badge" href="{STORE}"><img src="/assets/icons/download-on-the-app-store.svg" width="150" height="50" alt="Download SportsNerd on the App Store"></a></section>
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
         ((feature("season-comparisons"),"Season comparisons"),(feature("matchups"),"Matchups"),(feature("time-machine"),"Time Machine"))),
        ("college-basketball/", "College Basketball Stats and Research",
         "Explore men’s college basketball starts, historical seasons and player performance with clear comparisons.",
         ("Compare starts by completed games", "Use game count rather than calendar weeks. Nine games compares the same amount of basketball even when teams played on different dates."),
         ("Read efficiency alongside volume", "Check the stat, the sample and the qualifying group. A total and an efficiency rate answer different questions."),
         ((ARTICLE,"BYU after an 8–1 start"),(feature("stats-lab"),"Stats Lab"),(feature("time-machine"),"Time Machine"))),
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
