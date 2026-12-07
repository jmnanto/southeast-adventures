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
