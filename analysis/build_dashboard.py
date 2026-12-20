"""Build the static dashboard from versioned derived datasets (stdlib only)."""
import csv
import html
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
import json
from drivers import review_contrasts, cheapest, low_stars
from pathlib import Path
from recent_check import render as render_recent
from ranked_diagnostics import annotation_counts, robustness_summary, rows_html, topic_rows
from prepare_reviews import START, END, RULES, MARKETS

ROOT=Path(__file__).resolve().parent
DESCRIPTIONS={
"ranked_matchmaking":"Ranked / matchmaking", "rank_gap":"Explicit rank-gap wording",
"queue_wait":"Queue-wait language","bots":"Bot references","solo_party":"Solo / premade mentions",
"hero_balance":"Hero balance keywords","hero_design":"Hero design keywords","skins":"Skins / cosmetics",
"price_value":"Price / value language","payment_friction":"Payment issue keywords",
}

def read(name):
    with (ROOT/name).open(newline="",encoding="utf-8") as f:
        return list(csv.DictReader(f))

def pricing(rows):
    book={}
    for r in rows:
        m,qty,price=r["storefront"],int(r["tokens"]),Decimal(r["listed_price"])
        if (m,qty) in book or qty<=0 or price<=0 or ("USD" if m=="US" else "GBP")!=r["currency"]:
            raise ValueError("Invalid backing price table")
        book[m,qty]=price
    common=sorted(q for m,q in book if m=="US" and ("UK",q) in book)
    return [(q,book["US",q],book["UK",q]) for q in common]

def audit_table(rows):
    return "".join("<tr>"+"".join(f"<td>{html.escape(r[k])}</td>" for k in
                   ("sample_key","area","interpretation","what_is_not_established"))+"</tr>" for r in rows)

def build():
    reviews=read("reviews.csv")
    market_counts=Counter(r["storefront"] for r in reviews)
    lookup={r["sample_key"]:r for r in reviews}
    audits=read("audit.csv")
    forum=read("forum_cases.csv")
    if len({r["url"] for r in forum})!=len(forum) or any(not r["url"].startswith("https://www.reddit.com/r/honorofkings/comments/") for r in forum):
        raise ValueError("Unexpected forum source")
    def discussion(items):
        return "".join(f'<li>{html.escape(r["observation"])} <a href="{html.escape(r["url"],quote=True)}">Reddit · {html.escape(r["posted"])}</a></li>' for r in items)
    if len(lookup)!=len(reviews) or any(r["sample_key"] not in lookup for r in audits):
        raise ValueError("Duplicate or missing sample key")
    out=[]
    for m in ("Combined",*(code for _,code,_,_ in MARKETS)):
        sample=[r for r in reviews if m=="Combined" or r["storefront"]==m]
        data=[(k,sum(int(r[k]) for r in sample)) for k in RULES]
        data.sort(key=lambda kv:-kv[1])
        out.append(f'<section data-market="{m}" {"hidden" if m!="Combined" else ""}><p class="muted">{len(sample)} reviews in scope</p><div class="review-bars" aria-label="Review mention counts">' + "".join(f'<div class="review-bar"><span>{DESCRIPTIONS[k]}</span><i aria-hidden="true"><b style="width:{100*count/len(sample):.2f}%"></b></i><strong>{count}/{len(sample)}</strong></div>' for k,count in data) + '</div><details><summary>Review counts table</summary><table><thead><tr><th scope="col">Signal</th><th scope="col">Mentions</th></tr></thead><tbody>')
        out.extend(f'<tr><th scope="row">{DESCRIPTIONS[k]}</th><td>{count} / {len(sample)}</td></tr>' for k,count in data)
        out.append("</tbody></table></details></section>")
    unit=lambda p,q: (100*p/q).quantize(Decimal(".001"),rounding=ROUND_HALF_UP)
    price_rows="".join(f"<tr><th scope='row'>{q:,}</th><td>${u:.2f}</td><td>£{b:.2f}</td><td>${unit(u,q):.3f}</td><td>£{unit(b,q):.3f}</td></tr>" for q,u,b in pricing(read("token_prices.csv")))
    items=pricing(read("token_prices.csv"))
    ratio=lambda price, tokens, base: float(100*(price/tokens)/base)
    if not any(q==80 for q,_,_ in items):
        raise ValueError("Missing 80-token reference tier")
    base_us,base_uk=next((u/80,b/80) for q,u,b in items if q==80)
    price_index=[(q,ratio(u,q,base_us),ratio(b,q,base_uk)) for q,u,b in items]
    import json
    n=len(reviews)
    markets="".join(f'<option value="{code}">{name} ({market_counts[code]:,})</option>' for _,code,name,_ in MARKETS)
    counts=" · ".join(f'{code} {market_counts[code]:,}' for _,code,_,_ in MARKETS)
    sources="".join(f'<li><a href="https://apps.apple.com/{market}/app/honor-of-kings/id1619254071">{name}</a>: {market_counts[code]:,} reviews, feed pages 1–{pages}. <a href="https://itunes.apple.com/{market}/rss/customerreviews/page=1/id=1619254071/sortby=mostrecent/json">Review feed</a></li>' for market,code,name,pages in MARKETS)
    contrasts={flag:review_contrasts(reviews,flag) for flag in ("bots","solo_party","queue_wait")}
    def frac(num,den):
        return f"{num}/{den} ({100*num/den:.1f}%)"
    diagnostic_rows="".join(
        f'<tr><th scope="row">{name}</th>'
        +"".join(f'<td>{frac(*t)}</td>' for t in out["raw"])
        +"".join(f'<td>{p:.1f}%</td>' for p in out["adjusted"])+"</tr>"
        for (flag,name),out in zip((("bots","Bot wording"),("solo_party","Solo or premade wording"),("queue_wait","Wait wording")),contrasts.values())
    )
    bot=contrasts["bots"]
    ranked=[r for r in reviews if int(r["ranked_matchmaking"])]
    ranked_low_bot=frac(*low_stars(ranked,"bots",True))
    ranked_low_other=frac(*low_stars(ranked,"bots",False))
    sensitivity=json.loads((ROOT/"sensitivity.json").read_text())
    sensitivity_rows="".join(
        f'<tr><th scope="row">{r["scenario"]}</th><td>{r["p90Narrow"]:g} → {r["p90Adaptive"]:g} s</td>'
        f'<td>{r["pairedP90Drop"]:g} s</td><td>{r["spreadNarrow"]:g} → {r["spreadAdaptive"]:g}</td>'
        f'<td>{r["coverageNarrow"]:.1f}% → {r["coverageAdaptive"]:.1f}%</td></tr>'
        for r in sensitivity)
    gbp=[(q,k) for q,_,k in items]
    t1,t2=cheapest(1200,gbp),cheapest(1600,gbp)
    html_doc=(ROOT/"dashboard_template.html").read_text(encoding="utf-8")
    specific, broad_only = annotation_counts(reviews)
    replacements={
      "@@FRESH_CHECK@@":render_recent(read("recent_check.csv")),
      "@@SPECIFIC@@":specific, "@@BROAD_ONLY@@":broad_only, "@@TOPIC_ROWS@@":topic_rows(reviews),
      "@@ROBUSTNESS_ROWS@@":rows_html(reviews), "@@ROBUSTNESS_SUMMARY@@":robustness_summary(reviews),
      "@@N@@":f"{n:,}","@@MARKETS@@":markets,"@@MARKET_COUNTS@@":counts,"@@SOURCES@@":sources,
      "@@MM@@":str(sum(int(r["ranked_matchmaking"]) for r in reviews)),
      "@@DIAGNOSTIC@@":diagnostic_rows, "@@STRATA_N@@":str(bot["common"]),
      "@@RANK_BOT@@":frac(*bot["raw"][0]), "@@OTHER_BOT@@":frac(*bot["raw"][1]),
      "@@NATUS_BOT@@":frac(*bot["no_us"][0]), "@@NATUS_OTHER@@":frac(*bot["no_us"][1]),
      "@@LOW_WITH@@":ranked_low_bot,"@@LOW_WITHOUT@@":ranked_low_other,
      "@@SENSITIVITY@@":sensitivity_rows,
      "@@SKIN_COST_LO@@":f"{t1:.2f}", "@@SKIN_COST_HI@@":f"{t2:.2f}", "@@SKIN_COST_DELTA@@":f"{t2-t1:.2f}",
      "@@FROM@@":str(START),"@@TO@@":str(END),"@@REVIEW_TABLES@@":"".join(out),
      "@@AUDIT@@":audit_table(audits),"@@RANK_FORUM@@":discussion(forum[:4]),"@@HERO_FORUM@@":discussion(forum[4:5]),"@@PRICE_FORUM@@":discussion(forum[5:]), "@@BALANCE@@":str(sum(int(r["hero_balance"]) for r in reviews)), "@@SKINS@@":str(sum(int(r["skins"]) for r in reviews)),"@@PRICE@@":price_rows,"@@PRICE_INDEX@@":json.dumps(price_index),
    }
    for key,value in replacements.items():
        html_doc=html_doc.replace(key,value)
    if "@@" in html_doc: raise ValueError("Unresolved placeholder")
    return html_doc

if __name__=="__main__":
    content=build()
    (ROOT.parent/"findings.html").write_text(content,encoding="utf-8")
    redirect='<!doctype html><html lang="en"><meta charset="utf-8"><title>Honor of Kings | Player Feedback Intelligence</title><meta http-equiv="refresh" content="0; url=findings.html"><a href="findings.html">Open the updated research report</a></html>'
    for path in ("index.html","dashboard.html","report.html"):
        (ROOT.parent/path).write_text(redirect,encoding="utf-8")
