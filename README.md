# Honor of Kings: Player Feedback Intelligence

Independent portfolio pilot. Uses public US and UK App Store review feeds for the global Honor of Kings app from Tencent TiMi / Level Infinite. No affiliation or internal data. The App Store is the source; the default files do not contain review text, usernames, platform IDs or raw feed contents.

## Results at a glance

- **36 of 100** sampled reviews mentioned matchmaking, the most common tracked topic. This is an investigation lead, not a player-wide rate.
- A manual check of 12 commerce candidates separated a reported token top-up error from a complaint about cosmetic prices.

[Read the one-page brief (PDF)](Honor-of-Kings-Player-Feedback.pdf) · [Download the interactive report (HTML)](Honor-of-Kings-Player-Feedback.html)

## Open or reproduce

Open `Honor-of-Kings-Player-Feedback.html` in a browser; no server or API key. Use the storefront buttons and expand the audit. To rebuild from the included frozen derived snapshot, run:

```bash
python3 build.py
python3 -m unittest -v
```

Python 3.9+, standard library only. The Python workflow validates IDs, dates, ratings and known topic labels, then counts distinct reviews per topic and storefront. `template.html` governs the report. The optional `--frozen-feeds` mode is only for the two original exact feed files; the code guards by hash because labels are tied to their original positions. Those files are deliberately not bundled.

## Data provenance

Captured 18 Dec 2026: first available page sorted by most recent for app ID 1619254071, 50 entries per storefront:
- [US feed](https://itunes.apple.com/us/rss/customerreviews/page=1/id=1619254071/sortby=mostrecent/json)
- [GB feed](https://itunes.apple.com/gb/rss/customerreviews/page=1/id=1619254071/sortby=mostrecent/json)

Deduplicated on source review ID before assigning the namespaced sample keys. Feed dates are update dates, expressed in the local offset returned by the feed. Each included row is a derived record. A repeated download will return a moving sample, not reproduce these rows. Reviewers are self-selected; storefront is not residence and coverage periods differ. Do not interpret shares as prevalence in the player population.

## Topic rules and commerce audit

Five multi-label indicator groups count mentions, not sentiment or confirmed defects. The English keyword rules have selected Chinese terms; multilingual coverage has not been measured. The broad English/selected multilingual commerce filter was checked manually. The audit separates price/value, transaction errors, content and reward design, general judgement, unrelated in-game resources and context-only spending. Only candidates surfaced by that filter were reviewed. Not a validated NLP model. No estimates of recall or agreement. In particular, review volume is not payment volume.

## Next steps

- **Game trends / NLP:** Show how to triage review themes, inspect false positives, then test a larger independently labelled sample split by version and language.
- **Regional pricing / payments:** Demonstrate why a price complaint should not be counted as a checkout error. To investigate regional impact properly, take matched-window labelled samples and link only approved aggregate checkout/error data by storefront, version and time. The current case cannot compare actual payment channels or infer willingness to pay.
