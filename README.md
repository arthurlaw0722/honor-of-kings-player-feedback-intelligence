# Honor of Kings: Player Feedback Intelligence

**[Open dashboard](https://arthurlaw0722.github.io/honor-of-kings-player-feedback-intelligence/)** · [Original 100-review brief (PDF)](Honor-of-Kings-Player-Feedback.pdf)

Independent product analysis of Honor of Kings Global. The dashboard keeps three sources of evidence separate:

| Evidence | What it shows |
| --- | --- |
| **259 public App Store reviews** | 95 contained ranked or matchmaking language. Eight spot checks illustrate concrete themes and keyword misses, including how queue language can mean a design trade-off rather than a timed wait. |
| **Six matched token packs** | US and UK listed prices, plus local-currency cost per 100 tokens. This is a listing snapshot, not a checkout or sales study. |
| **Three simulated queue policies** | Identical synthetic arrivals replayed under tight, adaptive and open rating spreads. Compare match coverage, wait and lobby spread. No actual game telemetry or internal matchmaking formula is assumed. |

## Data

Five recent-review feed pages were requested per storefront on 19 December 2026. Records were deduplicated by source review ID; the retained UTC window is **7 July–8 December 2026** (US: 234; UK: 25). Counts are keyword mentions, not sentiment or population estimates. The exported data omit usernames, source review IDs and original text. The checked cases are selected examples, not a representative evaluation set.

[Listings: US](https://apps.apple.com/us/app/honor-of-kings/id1619254071) · [UK](https://apps.apple.com/gb/app/honor-of-kings/id1619254071) · [Review feed: US](https://itunes.apple.com/us/rss/customerreviews/page=1/id=1619254071/sortby=mostrecent/json) · [UK](https://itunes.apple.com/gb/rss/customerreviews/page=1/id=1619254071/sortby=mostrecent/json)

## Run locally

```sh
python3 analysis/build_dashboard.py
python3 -m unittest discover -s analysis -v
node analysis/queue_lab.test.js
```

Open `index.html` in a browser. The build uses Python 3.9+ and the standard library; Node is only needed for the simulation tests. The frozen derived datasets are under [analysis/](analysis/). The original pilot artifacts are kept at the repository root.

## Ranked queue log

[Field protocol](analysis/field_protocol.md) · [Blank CSV](analysis/ranked_log_template.csv). No match observations are bundled. The local summarizer keeps cancelled and timed-out attempts separate, and reports matched-only wait percentiles by party size.

```sh
python3 analysis/ranked_log.py path/to/your-observed-log.csv
```

Unofficial portfolio work; not affiliated with the game developer, publisher or Apple.
