"""Ranked review robustness checks and deterministic annotation sample."""
import argparse
import csv
import html
import random
from pathlib import Path

FLAGS = {
    "bots": "Bot wording",
    "solo_party": "Solo / premade wording",
    "queue_wait": "Explicit wait wording",
    "rank_gap": "Explicit rank-gap wording",
}
KEY = "ranked_matchmaking"
SAMPLE_PLAN = (("specific", 30), ("broad_only", 45), ("untagged", 45))
SEED = 20261221


def on(row, key):
    value = row[key]
    if value not in ("0", "1"):
        raise ValueError(f"Invalid flag: {key}")
    return value == "1"


def strata(reviews):
    result = {label: [] for label, _ in SAMPLE_PLAN}
    seen = set()
    for row in reviews:
        key = row["sample_key"]
        if not key or key in seen:
            raise ValueError("Missing or duplicate review key")
        seen.add(key)
        if not on(row, KEY):
            group = "untagged"
        elif any(on(row, flag) for flag in FLAGS):
            group = "specific"
        else:
            group = "broad_only"
        result[group].append(key)
    return result


def sample(reviews):
    rng = random.Random(SEED)
    groups = strata(reviews)
    out = []
    for group, count in SAMPLE_PLAN:
        population = sorted(groups[group])
        if len(population) < count:
            raise ValueError(f"Not enough reviews in {group} for this audit plan")
        out.extend((key, group, len(population), count) for key in rng.sample(population, count))
    rng.shuffle(out)
    return out


def comparison(reviews, flag):
    groups = {True: [0, 0], False: [0, 0]}
    for row in reviews:
        side = groups[on(row, KEY)]
        side[0] += int(on(row, flag))
        side[1] += 1
    return groups[True], groups[False]


def as_fraction(pair):
    events, total = pair
    return f"{events}/{total} ({events/total:.1%})" if total else "Not available"


def gap(left, right):
    if not left[1] or not right[1]:
        return None
    return 100 * (left[0] / left[1] - right[0] / right[1])


def rows_html(reviews):
    scopes = [("All storefronts", reviews)]
    scopes.extend(
        (f"Excluding {store}", [r for r in reviews if r["storefront"] != store])
        for store in sorted({r["storefront"] for r in reviews})
    )
    result = []
    for label, rows in scopes:
        left, right = comparison(rows, "bots")
        delta = gap(left, right)
        change = f"{delta:+.1f} pp" if delta is not None else "Not available"
        result.append(
            f'<tr><th scope="row">{html.escape(label)}</th>'
            f"<td>{as_fraction(left)}</td><td>{as_fraction(right)}</td><td>{change}</td></tr>"
        )
    return "".join(result)


def robustness_summary(reviews):
    stores = {r["storefront"] for r in reviews}
    differences = [
        gap(*comparison([r for r in reviews if r["storefront"] != store], "bots"))
        for store in stores
    ]
    if differences and all(d is not None and d > 0 for d in differences):
        return f"The ranked-tagged gap stays positive after excluding any one storefront ({min(differences):.1f}–{max(differences):.1f} percentage points)."
    return "Check the sign and available denominators in each exclusion below."


def topic_rows(reviews):
    ranked = [r for r in reviews if on(r, KEY)]
    return "".join(
        f'<tr><th scope="row">{label}</th><td>{as_fraction([sum(on(r, key) for r in ranked), len(ranked)])}</td></tr>'
        for key, label in FLAGS.items()
    )


def annotation_counts(reviews):
    groups = strata(reviews)
    return str(len(groups["specific"])), str(len(groups["broad_only"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for private sample sheets")
    parser.add_argument("--reviews", type=Path, default=Path(__file__).with_name("reviews.csv"))
    args = parser.parse_args()
    with args.reviews.open(encoding="utf-8", newline="") as f:
        selected = sample(list(csv.DictReader(f)))
    args.output.mkdir()
    for name, header, rows in (
        ("labels.csv", ("sample_key", "ranked", *FLAGS, "valence", "label_notes"), ((r[0], *("" for _ in range(7))) for r in selected)),
        ("crosswalk.csv", ("sample_key", "stratum", "population_n", "sample_n"), selected),
    ):
        with (args.output / name).open("x", encoding="utf-8", newline="") as f:
            out = csv.writer(f)
            out.writerow(header)
            out.writerows(rows)


if __name__ == "__main__":
    main()

