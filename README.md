# Honor of Kings: Player Feedback Intelligence

**[Read the product case study](https://arthurlaw0722.github.io/honor-of-kings-player-feedback-intelligence/findings.html#case-study)** · [Executive decision brief](https://arthurlaw0722.github.io/honor-of-kings-player-feedback-intelligence/decision.html) · [Evidence explorer](https://arthurlaw0722.github.io/honor-of-kings-player-feedback-intelligence/findings.html#feedback)

Independent product analysis of Honor of Kings Global. The report organises App Store reviews, community examples and published prices around ranked queues, heroes and cosmetics. Quantitative counts and qualitative cases keep their own denominators:

| Evidence | What it shows |
| --- | --- |
| **1,201 App Store reviews** | 365 contained ranked or matchmaking language. Eight spot checks illustrate concrete themes and keyword misses, including how queue language can mean a design trade-off rather than a timed wait. |
| **Seven public forum cases** | Selected r/HonorOfKings threads add context on party queues, season resets, hero balance and how skins are acquired. Excluded from review counts. |
| **Six matched token packs** | US and UK listed prices, plus local-currency cost per 100 tokens. This is a listing snapshot, not a checkout or sales study. |
| **Three simulated queue policies** | Identical synthetic arrivals replayed under tight, adaptive and open rating spreads. Compare match coverage, wait and lobby spread. No actual game telemetry or internal matchmaking formula is assumed. |

## Data

Public Apple recent-review feeds were collected on 19 December 2026 and deduplicated by review ID. The retained UTC window is **1 January–8 December 2026**. Some storefronts hit the page cap before the start date; these are not complete matched cohorts. Counts are keyword mentions, not sentiment or population estimates. Derived rows omit usernames, source review IDs and original text. Rules are primarily English with selected Chinese, Malay, Indonesian and Vietnamese phrases. The eight checked review cases and seven forum cases are qualitative examples, not a validation set.

| App Store | Reviews | Feed pages read |
| --- | ---: | ---: |
| [United States](https://apps.apple.com/us/app/honor-of-kings/id1619254071) | 387 | 1–8 |
| [United Kingdom](https://apps.apple.com/gb/app/honor-of-kings/id1619254071) | 47 | 1–4 |
| [Canada](https://apps.apple.com/ca/app/honor-of-kings/id1619254071) | 59 | 1–6 |
| [Australia](https://apps.apple.com/au/app/honor-of-kings/id1619254071) | 57 | 1–6 |
| [Singapore](https://apps.apple.com/sg/app/honor-of-kings/id1619254071) | 89 | 1–6 |
| [Philippines](https://apps.apple.com/ph/app/honor-of-kings/id1619254071) | 181 | 1–6 |
| [Malaysia](https://apps.apple.com/my/app/honor-of-kings/id1619254071) | 289 | 1–6 |
| [Indonesia](https://apps.apple.com/id/app/honor-of-kings/id1619254071) | 92 | 1–3 |

[Forum case notes and links](analysis/forum_cases.csv) are sampled by topic and paraphrased. They do not measure how common a complaint is.

[Listings: US](https://apps.apple.com/us/app/honor-of-kings/id1619254071) · [UK](https://apps.apple.com/gb/app/honor-of-kings/id1619254071) · [Review feed: US](https://itunes.apple.com/us/rss/customerreviews/page=1/id=1619254071/sortby=mostrecent/json) · [UK](https://itunes.apple.com/gb/rss/customerreviews/page=1/id=1619254071/sortby=mostrecent/json)

## Recent-window check

A second capped App Store sample uses the same ranked and bot wording rules on review update dates from **9–19 December 2026 UTC**. Up to two publicly available feed pages per storefront were fetched on 21 December UTC+8 (20 December UTC), then filtered to that fixed window. Its [anonymous aggregates](analysis/recent_check.csv) are separate from the original 1,201 reviews. Apply the original rules unchanged with `python3 analysis/recent_check.py path/to/archived-feeds output.csv`. The expected names are storefront code and page, for example `us-1.json`. No review text or source IDs are stored. The sample tests whether a wording pattern appears later, not whether bot incidence changed.

## Run locally

```sh
python3 analysis/build_dashboard.py
python3 analysis/build_decision.py
python3 -m unittest discover -s analysis -v
node analysis/queue_lab.test.js
node --test analysis/checkout_scenario.test.js
node analysis/replay_sensitivity.js  # optional: regenerate the fixed-seed simulation table
```

Use `python3 -m http.server 8000` at the repository root and open `http://localhost:8000/`. The full research report remains at `findings.html`. The build uses Python 3.9+ and the standard library; Node is only needed for the simulation tests. The frozen derived datasets are under [analysis/](analysis/). The original pilot artifacts are kept at the repository root.

## How the findings were tested

Ranked-tagged vs other reviews are compared by theme, both raw and standardised to a shared storefront / text-length mix. The queue experiment tests three arrival densities with 12 reproducible paired seeds at each density. The price sensitivity example uses a discrete least-cost repeat-pack calculation; token requirements are hypothetical, not measured draw outcomes.

## Ranked issue audit

[Ranked diagnostic](https://arthurlaw0722.github.io/honor-of-kings-player-feedback-intelligence/findings.html#ranked-evidence) separates reported issues, robustness checks, synthetic replays and measurements still to collect.

```sh
python3 analysis/ranked_diagnostics.py /path/to/new-private-audit-folder
```

The command selects 120 distinct IDs with a fixed seed (30 specific, 45 broad-only, 45 untagged) and shuffles the blind label sheet. The crosswalk keeps sample sizes and denominators separate. Keep it away from labelers until coding is complete. The sample is **not already labelled** and the public snapshot omits original comments; use the original source snapshot where available, without substituting unrelated reviews under old IDs. Do not commit raw review text or player identifiers. Mark unavailable source records separately. Estimate population rates only with stratum weights and account for missing labels; do not pool the deliberately disproportionate sample as if it were a simple random draw.

## Ranked queue log

[Field protocol](analysis/field_protocol.md) · [Blank CSV](analysis/ranked_log_template.csv). No match observations are bundled. The local summarizer keeps cancelled and timed-out attempts separate, and reports matched-only wait percentiles by party size.

```sh
python3 analysis/ranked_log.py path/to/your-observed-log.csv
```

Cover: original, unofficial fan illustration. Unofficial portfolio work; not affiliated with the game developer, publisher or Apple.
