"""Build the static dashboard from versioned derived datasets (stdlib only)."""
import csv
import html
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from prepare_reviews import START, END, RULES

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
    if len(lookup)!=len(reviews) or any(r["sample_key"] not in lookup for r in audits):
        raise ValueError("Duplicate or missing sample key")
    out=[]
    for m in ("Combined","US","UK"):
        sample=[r for r in reviews if m=="Combined" or r["storefront"]==m]
        data=[(k,sum(int(r[k]) for r in sample)) for k in RULES]
        out.append(f'<section data-market="{m}" {"hidden" if m!="Combined" else ""}><p class="muted">{len(sample)} reviews in scope</p><table><thead><tr><th scope="col">Signal</th><th scope="col">Mentions</th></tr></thead><tbody>')
        out.extend(f'<tr><th scope="row">{DESCRIPTIONS[k]}</th><td>{count} / {len(sample)}</td></tr>' for k,count in data)
        out.append("</tbody></table></section>")
    unit=lambda p,q: (100*p/q).quantize(Decimal(".001"),rounding=ROUND_HALF_UP)
    price_rows="".join(f"<tr><th scope='row'>{q:,}</th><td>${u:.2f}</td><td>£{b:.2f}</td><td>${unit(u,q):.3f}</td><td>£{unit(b,q):.3f}</td></tr>" for q,u,b in pricing(read("token_prices.csv")))
    n=len(reviews)
    html_doc=(ROOT/"dashboard_template.html").read_text(encoding="utf-8")
    replacements={
      "@@N@@":str(n),"@@US@@":str(market_counts["US"]),"@@UK@@":str(market_counts["UK"]),
      "@@MM@@":str(sum(int(r["ranked_matchmaking"]) for r in reviews)),
      "@@FROM@@":str(START),"@@TO@@":str(END),"@@REVIEW_TABLES@@":"".join(out),
      "@@AUDIT@@":audit_table(audits),"@@PRICE@@":price_rows,
    }
    for key,value in replacements.items():
        html_doc=html_doc.replace(key,value)
    if "@@" in html_doc: raise ValueError("Unresolved placeholder")
    return html_doc

if __name__=="__main__":
    (ROOT.parent/"index.html").write_text(build(),encoding="utf-8")
