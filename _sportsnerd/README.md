# SportsNerd web research

Run `python _sportsnerd/render.py` from the website checkout to regenerate the tracked static pages, overview navigation and research entries in the existing sitemap. Run the same command with `--check` to detect drift. Existing GitHub Pages hosting serves the HTML directly. Visitors and crawlers need no runtime JavaScript, private network access or API credentials.

## Editorial structure

The overview leads to Football, Basketball, Insights and Features. Features provides topic guides for Season Comparisons, Matchups, Time Machine and Stats Lab. The Insights listing leads to the BYU article. Sport hubs can link to future `college-football/teams/{team}/` and `college-basketball/teams/{team}/` pages once their research is ready. The team template supports introductory analysis, historical comparisons, related articles and a store CTA. Use accessible palette overrides or neutral colors and plain-text team names. No empty team pages are emitted.

The landing template serves sport hubs and feature pages. The article template provides findings, an accessible visual and table, coverage, methodology, attribution, related links and editorial dates. Set `byu_8_1_published_on` in `config.json` to the actual publication date (YYYY-MM-DD) and regenerate. That one value drives both the visible Published date and Article `datePublished`. Before release, the page displays only its update date. Use the existing release captures for feature images. These pages reuse the company wordmark, App Store badge and the root site’s existing `/storekeeper/assets/pages.css` and `/css/seo-refresh.css` style files.

## Verification and publication boundary

The BYU prototype was independently recalculated from the read-only cached SportsNerd basketball snapshot using `Analytics.history` and `Analytics.closed`, with the current reviewed cancellation correction. The cutoff was December 6, 2026 UTC. The exact checkpoint rule was eight wins and one loss with no ties after nine completed games. Each of 21 prior seasons reached the checkpoint. Four matched, and all four had confirmed finals. The cached snapshot only had eight completed 2026–27 games, so this is a cohort study for a selected 8–1 checkpoint. The article makes no current-season assertion. No provider requests were used. The article includes only those four derived final and post-checkpoint records, plus aggregate coverage.

Both official [CFBD terms](https://collegefootballdata.com/terms) and [CBBD terms](https://collegebasketballdata.com/terms), effective August 12, 2026, permit independent derived research and charts and reasonable factual display as part of a larger product. They prohibit bulk redistribution, raw datasets or feeds, database mirrors, substitutes for the API, and credential exposure. The SportsNerd policy is stricter where applicable. Keep the source snapshot, normalized rows, private endpoints, keys and full analytical responses in the private workspace. Review rights and scope before adding a new input, official branding, a new export type or a larger repeated dataset. Keep provider attribution on articles.

## Later static research generation

1. Run the existing engine against a pinned private snapshot with a declared UTC cutoff. Reuse the observed chronology and season-closure rules. For record-based studies, validate the checkpoint match and distinguish unresolved finals from losses.
2. Keep the publication boundary small. Pass a reviewed list of derived aggregates, coverage, units, methodology, and attribution to the website template. Disallow raw response objects, observation series, raw IDs, and broad standings or schedule exports.
3. Render deterministic HTML, accessible tables and original charts from that small artifact. Compare a digest of the approved result and methodology against the prior candidate. Update only if inputs change the published result or its declared coverage. Use the same tables for editorial spot-checking.
4. Open a review PR. Keep editorial approval and provider-rights review ahead of publication. No live content service or automated publishing is needed for Phase 1.

## Standalone domain

Set the public canonical origin and base path in `config.json`, regenerate, and publish the contents of `sportsnerd/` at the new base. Relative navigation, gallery and SportsNerd assets follow the section. Copy the few shared styles and brand/store files listed above to the same root paths, or replace those shared imports in the common shell and overview template. Retain company links where they are intended to return to the parent site. Generate a sitemap for the new host and update its robots sitemap pointer. Add permanent redirects from the old product, legal, support, and research URLs, update external links, and verify canonical, Open Graph and breadcrumb URLs at the new origin. No domain or hosting change is part of this PR.


## Phase 2 representative research

The four new routes are Ohio State football history, Duke men’s basketball history, the Michigan–Ohio State rivalry and a true shooting calculator. Team and rivalry tables are bounded to regular-season play. Ohio State football and the rivalry cover 2006–2025. Duke covers 2005–06 through 2025–26. The common cutoff is July 1, 2026 UTC and the source is the existing private Phase 4C-era cache. No upstream requests were made. In 2010, Ohio State's 11–1 on-field regular-season record is shown with its vacatur note. The vacated game is excluded from rivalry credits and era means. The 2020 no-contest is not a win, loss or tie. The Duke table flags the seasons with unresolved listings.

The provider's regular-season label sometimes includes conference championships or tournament games. The exporter stops Ohio State at the Michigan finale (or the canceled 2020 finale date), and Duke at the last non-neutral North Carolina game. Spot-check the boundary against official schedules before using either template on another team. These intentionally scoped rules must not be copied to unrelated teams. The checkpoint insight groups seasons by their first nine completed results and compares average season winning percentages over the observed games that followed game nine.

The published-source snapshot is never needed to render the website. To independently revalidate the reviewed aggregate JSON, run this locally with an authorized private cache and the app engine checkout:

```text
python _sportsnerd/extract_phase2.py --engine /path/to/SportsNerd --snapshot /path/to/private/snapshot
```

Compare stdout to `phase2-results.json` and review any differences before updating it. The only committed data is two teams’ aggregated season records, 19 selected rivalry scorelines, one common-opponent aggregate, and two worked box-score examples. Reuse the rights and data handling limits above. True shooting uses the standard 0.44 approximation and computes locally in the visitor’s browser. The article and worked examples are readable with JavaScript disabled.

**Expansion estimate.** A team page with known regular-season boundaries and complete coverage should take roughly 1–2 hours of editorial and validation work with this template; a rivalry roughly 2–3 hours including vacatur, cancellations and opponent checks. Ambiguous boundaries or incomplete coverage may require more source verification. Review sample outputs before expanding the extractor or publishing additional routes.


## Phase 2B review workflow

Add teams to `phase2b-scopes.json` with verified boundaries, a stable source identity, optional aggregate metric fields and explicit data quality notes. Add an editorial entry to `phase2b-editorial.json` with the route, question or analysis profile, explanatory sources, links and CTA. The configured team and rivalry renderers use the existing templates. Additional analyses can reuse the streak, era, perfect checkpoint, scoring-window or head-to-head profiles. Empty comparison groups yield an explicit coverage explanation. Unresolved and known partial seasons stay visible as observations and do not enter the selected headline comparisons. Abbreviated years have their own notes; the Kentucky checkpoint profile requires 15 completed games. The default rivalry scope is verified regular-season meetings. Known vacated wins can be listed separately from credited outcomes.

To reproduce the reviewed inputs, call `python _sportsnerd/extract_phase2b.py --engine /path/to/SportsNerd --snapshot /path/to/private/snapshot` and compare stdout to `phase2b-results.json` before proposing a new editorial draft. The exporter uses the existing read-only engine and a July 1, 2026 UTC cutoff. Football records are bounded by the chosen regular-season finale. UConn and Kentucky use explicit final dates because source season types can include conference tournament games. The BYU basketball comparison uses observed regular-season games through the end of February. The three confirmed missing Kentucky wins in 2017–18 are described inline through the official Kentucky recap, and no extra game records were added to the private or public data.

The website keeps only reviewed season aggregates, the scoped rivalry score lines, and two small calculator examples. Contextual CTAs accompany each research insight and closing CTAs link to the same App Store listing. No automated publication, network calls from the calculators, ongoing infrastructure, or public source database is required.

## Phase 2C design review

The seven representative pages opt into the shared research styles through the route-to-promotion mapping in the renderer. Add routes to that mapping after design approval. The other research pages retain their prior rendered HTML. The new presentation uses the existing company brand, SportsNerd icon, App Store badge and Time Machine screenshot.

The sport directories link to research that already exists on the branch. The football hub and Ohio State report share the nine-game cohort calculation. The basketball hub and BYU article share the four matched records. Charts use native SVG or labeled CSS bars, and their values are also available in text or tables. Generate from the reviewed JSON and content already in this repository.
