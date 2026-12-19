"""Descriptive review contrasts and a local-currency token sensitivity calculation."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction

def review_contrasts(rows, flag):
    ranked=[r for r in rows if int(r["ranked_matchmaking"])]
    other=[r for r in rows if not int(r["ranked_matchmaking"])]
    def tally(x):
        return sum(int(r[flag]) for r in x),len(x)
    by=defaultdict(list)
    for r in rows:
        by[r["storefront"],r["text_length_band"]].append(r)
    num=[Fraction(0),Fraction(0)]
    common=0
    for group in by.values():
        strata=[[r for r in group if int(r["ranked_matchmaking"])==i] for i in (1,0)]
        if min(map(len,strata))<3:
            continue
        common+=len(group)
        for i,xs in enumerate(strata):
            k,n=tally(xs)
            num[i]+=len(group)*Fraction(k,n)
    return {"raw":[tally(ranked),tally(other)],
            "no_us":[tally([r for r in group if r["storefront"]!="US"]) for group in (ranked,other)],
            "adjusted":[float(100*x/common) if common else None for x in num],
            "common":common}

def low_stars(rows, tag, active):
    ok=[r for r in rows if bool(int(r[tag]))==active]
    return sum(int(r["stars"])<=2 for r in ok),len(ok)

def cheapest(target, packs):
    """Minimum displayed repeat-pack cost to reach target, allowing unused tokens."""
    if target<=0 or not packs or any(q<=0 or p<=0 for q,p in packs):
        raise ValueError("Need positive target and valid packs")
    limit=target+max(q for q,_ in packs)-1
    exact=[None]*(limit+1)
    exact[0]=Decimal(0)
    for n in range(1,limit+1):
        choices=[exact[n-q]+p for q,p in packs if n>=q and exact[n-q] is not None]
        if choices:
            exact[n]=min(choices)
    return min(x for x in exact[target:] if x is not None)
