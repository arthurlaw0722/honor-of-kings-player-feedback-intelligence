"""Build a short decision memo and its reproducible snapshot calculations."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from html import escape
from build_dashboard import ROOT,read
from drivers import cheapest

def audit():
    review={r["sample_key"]:r for r in read("reviews.csv")}
    weights={(int(r["rule_match"]),int(r["low_rating"])):int(r["matched_frame_n"]) for r in read("decision_audit_frame.csv")}
    cells=defaultdict(list)
    seen=set()
    for row in read("decision_audit.csv"):
        k=row["sample_key"]
        if k in seen or int(row["semantic_match"]) not in (0,1):
            raise ValueError("Invalid audit row")
        seen.add(k)
        source=review[k]
        cells[int(source["ranked_matchmaking"]),int(int(source["stars"])<=2)].append(int(row["semantic_match"]))
    if set(cells)!=set(weights) or any(len(v)!=8 for v in cells.values()):
        raise ValueError("Unexpected sampling frame")
    observed_hits=sum(sum(v) for (tag,_),v in cells.items() if tag==1)
    observed_misses=sum(sum(v) for (tag,_),v in cells.items() if tag==0)
    approximate_positives={tag:sum(Fraction(weights[k]*sum(v),len(v)) for k,v in cells.items() if k[0]==tag) for tag in (0,1)}
    prec=100*approximate_positives[1]/sum(n for (tag,_),n in weights.items() if tag==1)
    sens=100*approximate_positives[1]/sum(approximate_positives.values())
    return observed_hits,observed_misses,float(prec),float(sens),sum(weights.values())

def prices():
    packs={}
    for row in read("token_prices.csv"):
        packs.setdefault(row["storefront"],[]).append((int(row["tokens"]),Decimal(row["listed_price"])))
    return {(market,qty):cheapest(qty,p) for market,p in packs.items() for qty in (990,1688)}

def main():
    hit,miss,precision,sensitivity,frame=audit()
    q=prices()
    replacements={
        "@@HIT@@":str(hit),"@@MISSED@@":str(miss),"@@FRAME@@":f"{frame:,}",
        "@@PRECISION@@":f"{precision:.0f}%","@@SENSITIVITY@@":f"{sensitivity:.0f}%",
        "@@UK_LOW@@":f"£{q['UK',990]:.2f}","@@UK_HIGH@@":f"£{q['UK',1688]:.2f}",
        "@@US_LOW@@":f"${q['US',990]:.2f}","@@US_HIGH@@":f"${q['US',1688]:.2f}",
    }
    page=(ROOT/"decision_template.html").read_text(encoding="utf-8")
    for k,v in replacements.items():page=page.replace(k,escape(v))
    if "@@" in page: raise ValueError("Unresolved value in brief")
    (ROOT.parent/"decision.html").write_text(page,encoding="utf-8")

if __name__=="__main__":
    main()
