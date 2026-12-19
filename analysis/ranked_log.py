"""Summarize your own opt-in ranked queue log; never read accounts or game APIs."""
import csv
import math
import sys
from collections import defaultdict
from datetime import datetime, timedelta

FIELDS=("queued_utc","wait_seconds","status","party_size","tier_spread","source")

def percentile(values,p):
    return sorted(values)[math.ceil(p*len(values))-1] if values else None

def summarize(readable):
    reader=csv.DictReader(readable)
    if tuple(reader.fieldnames or ())!=FIELDS:
        raise ValueError("Use the provided CSV template")
    groups=defaultdict(list)
    for row in reader:
        stamp=datetime.fromisoformat(row["queued_utc"].replace("Z","+00:00"))
        seconds=float(row["wait_seconds"])
        size=int(row["party_size"])
        status=row["status"]
        spread=int(row["tier_spread"]) if row["tier_spread"] else None
        if (not math.isfinite(seconds) or not 0<=seconds<=7200 or stamp.utcoffset()!=timedelta(0)
            or status not in {"matched","cancelled","timed_out"} or size not in range(1,6)
            or (spread is not None and (spread<0 or status!="matched"))
            or row["source"]!="self_observed"):
            raise ValueError("Invalid status, wait, UTC time, party size, spread or source")
        groups[size].append((seconds,status,spread))
    results={}
    for size,rows in sorted(groups.items()):
        match=[x for x in rows if x[1]=="matched"]
        ks=[x[2] for x in match if x[2] is not None]
        strata=[[s for s,_,k in match if k is not None and (k>=2 if cutoff==2 else k==cutoff)]
                for cutoff in range(3)]
        results[size]={"attempts":len(rows),"matched":len(match),
                       "cancelled":sum(x[1]=="cancelled" for x in rows),"timed_out":sum(x[1]=="timed_out" for x in rows),
                       "matched_p50_seconds":percentile([x[0] for x in match],.5),
                       "matched_p90_seconds":percentile([x[0] for x in match],.9),
                       "visible_spread_known":len(ks),"visible_spread_median":percentile(ks,.5),
                       "spread_bands":{label:{"n":len(s),"matched_p50_seconds":percentile(s,.5)}
                                       for label,s in zip(("0","1","2+"),strata)}}
    return results
if __name__=="__main__":
    import json
    with open(sys.argv[1],encoding="utf-8",newline="") as f:
        result=summarize(f)
    print(json.dumps({"data":"Self-observed attempts only; wait metrics conditional on being matched",
                      "party_sizes":result},indent=2))
