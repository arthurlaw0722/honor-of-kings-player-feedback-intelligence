"""Create and render a separately sourced recent-review check (no raw text is exported)."""
import argparse
import csv
from datetime import date, datetime, timezone
from html import escape
import json
from pathlib import Path

from prepare_reviews import MARKETS, PATTERNS

START = date(2026, 12, 9)
END = date(2026, 12, 19)
PAGES = (1, 2)
COLS = ("storefront", "pages_available", "oldest_seen_utc",
        "ranked_n", "ranked_bot_n", "other_n", "other_bot_n")


def aggregate(feeds):
    seen = set()
    results = []
    for market, label, _, _ in MARKETS:
        m = dict.fromkeys(COLS, 0)
        m.update(storefront=label, oldest_seen_utc="")
        dates = []
        for page in PAGES:
            source = feeds / f"{market}-{page}.json"
            if not source.is_file():
                continue
            feed = json.loads(source.read_text(encoding="utf-8"))["feed"]
            m["pages_available"] += 1
            for row in feed.get("entry", []):
                if "im:rating" not in row:
                    continue
                stamp = datetime.fromisoformat(row["updated"]["label"]).astimezone(timezone.utc).date()
                dates.append(stamp)
                if not START <= stamp <= END:
                    continue
                key = row["id"]["label"]
                if key in seen:
                    continue
                seen.add(key)
                text = row["title"]["label"] + "\n" + row["content"]["label"]
                code = "ranked" if PATTERNS["ranked_matchmaking"].search(text) else "other"
                m[code + "_n"] += 1
                m[code + "_bot_n"] += bool(PATTERNS["bots"].search(text))
        if dates:
            m["oldest_seen_utc"] = min(dates).isoformat()
        results.append(m)
    return results


def compare(rows):
    cols = COLS[3:]
    r, rb, o, ob = [sum(int(row[k]) for row in rows) for k in cols]
    if not (0 <= rb <= r and 0 <= ob <= o) or not r or not o:
        raise ValueError("A valid recent check needs both review groups")
    return r, rb, o, ob


def render(rows):
    r, rb, o, ob = compare(rows)
    direction = "the same direction" if rb/r > ob/o else ("the reverse direction" if rb/r < ob/o else "no gap")
    markets = sum(int(row["ranked_n"])+int(row["other_n"])>0 for row in rows)
    pages = sum(int(row["pages_available"]) for row in rows)
    body = "".join(f'<tr><th scope="row">{escape(row["storefront"])}</th>'
                   f'<td>{int(row["pages_available"])}</td>'
                   f'<td>{escape(row["oldest_seen_utc"] or "Unavailable")}</td>'
                   f'<td>{int(row["ranked_bot_n"])}/{int(row["ranked_n"])}</td>'
                   f'<td>{int(row["other_bot_n"])}/{int(row["other_n"])}</td></tr>' for row in rows)
    return (
      '<div class="takeaway" id="fresh-check"><strong>Does the ranked signal appear in later reviews?</strong>'
      f'<p>A separate <b>{r+o}-review check</b> ({START:%d}–{END:%d %B %Y}, UTC timestamps, '
      f'{markets} storefronts with eligible reviews) showed {direction}: bot wording appeared in '
      f'<b>{rb}/{r} ({rb/r:.1%})</b> ranked-tagged reviews and <b>{ob}/{o} ({ob/o:.1%})</b> others. '
      'The same rules were carried over unchanged. This checks a wording signal outside the original date window, not real bot incidence or a patch effect.</p>'
      '<details><summary>Recent-window source coverage</summary><p>'
      f'{pages}/16 first-two-page feeds returned. The distribution of storefronts, review lengths '
      'and reviewer activity can differ from the original sample. Review updates are not gameplay timestamps. '
      'This is a capped convenience sample, not a complete period or an independently human-labelled dataset.</p>'
      '<div class="tabwrap" tabindex="0"><table><thead><tr><th scope="col">Storefront</th><th scope="col">Pages</th>'
      '<th scope="col">Oldest fetched (UTC)</th><th scope="col">Ranked bot wording</th>'
      '<th scope="col">Other bot wording</th></tr></thead><tbody>'+body+'</tbody></table></div></details></div>'
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feeds", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = aggregate(args.feeds)
    compare(rows)
    with args.output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
