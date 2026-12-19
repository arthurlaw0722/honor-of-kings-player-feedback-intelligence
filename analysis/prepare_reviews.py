"""Convert saved Apple feed JSON into an anonymous, fixed-window snapshot."""
import csv
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path

START, END = date(2026, 1, 1), date(2026, 12, 8)
MARKETS = (("us","US","United States",8),("gb","UK","United Kingdom",4),("ca","CA","Canada",6),("au","AU","Australia",6),("sg","SG","Singapore",6),("ph","PH","Philippines",6),("my","MY","Malaysia",6),("id","ID","Indonesia",3))
OUT = Path(__file__).resolve().parent / "reviews.csv"
RULES = {
    "ranked_matchmaking": r"match[ -]?making|ranked\s+(?:match|queue|game)|匹配|配對|排位|pencocokan|padanan|naik rank",
    "rank_gap": r"(?:rank|skill|tier|level)\s*(?:gap|difference|disparity|mismatch)|mismatch(?:ed)?\s+(?:rank|skill)|段位差|段位不[同一]|跨段",
    "queue_wait": r"\b(?:queue|queuing|queueing|matchmaking)\s+(?:time|wait)|\b(?:wait(?:ed|ing)?|queue(?:d)?)\s+(?:for\s+)?\d+\s*(?:mins?|minutes?|seconds?)|排队.{0,6}(?:分钟|太久)|排隊.{0,6}(?:分鐘|太久)|匹配.{0,6}(?:太久|超时|超時)",
    "bots": r"\b(?:bot|bots)\b|機器人|机器人",
    "solo_party": r"\b(?:solo[ -]?(?:q|queue)|premade|pre-made|five[- ]stack|duo queue|trio queue)\b|單排|单排|五排",
    "hero_balance": r"hero balance|(?:hero|champion|character).{0,30}\b(?:op|nerf|buff|overpowered)\b|\b(?:nerf|buff|overpowered)\w*\b|英雄平衡|英雄太強|英雄太强",
    "hero_design": r"character design|hero design|hero voice|voice.?over|character lore|英雄设计|英雄設計|英雄配音",
    "skins": r"\bskins?\b|cosmetics?|皮肤|皮膚",
    "price_value": r"\b(?:expensive|overpriced|too pricey|too much money|pay[ -]to[ -]win)\b|太贵|太貴|不值|terlalu mahal",
    "payment_friction": r"(?:top[ -]?up|recharg|charg|purchas|pay(?:ment|ing)?|refund|充值|付款|支付).{0,42}(?:fail|error|problem|stuck|twice|not receiv|didn.t receiv|失败|失敗|不到账|不到賬|未到帳)|(?:fail|error|failed|problem).{0,30}(?:top[ -]?up|recharg|charg|purchas|payment)|lỗi\s+nạp\s+token|gagal\s+top[ -]?up|gagal\s+bayar",
}
PATTERNS={k:re.compile(v,re.I|re.S) for k,v in RULES.items()}
FIELDS=("sample_key","storefront","updated_utc","stars","version","text_length_band",*RULES)

def parse(folder):
    seen=set()
    market_counts={code:0 for _,code,_,_ in MARKETS}
    for m, market, _, pages in MARKETS:
        for page in range(1,pages+1):
            entries=json.loads((folder/f"{m}-{page}.json").read_text(encoding="utf-8"))["feed"].get("entry",[])
            for x in entries:
                get=lambda k: x.get(k,{}).get("label","")
                if not get("im:rating") or not get("id"):
                    continue
                identity=get("id")
                if identity in seen:
                    continue
                seen.add(identity)
                day=datetime.fromisoformat(get("updated")).astimezone(timezone.utc).date()
                if not START <= day <= END:
                    continue
                market_counts[market]+=1
                combined=get("title")+"\n"+get("content")
                version=get("im:version")
                version=version if re.fullmatch(r"[0-9.]{1,24}",version) else ""
                yield {"sample_key":f"{market}-{market_counts[market]:03}","storefront":market,
                       "updated_utc":str(day),"stars":int(get("im:rating")),"version":version,
                       "text_length_band":"short" if len(combined)<120 else "mid" if len(combined)<400 else "long",
                       **{k:int(bool(p.search(combined))) for k,p in PATTERNS.items()}}, combined

def main():
    rows=list(parse(Path(sys.argv[1])))
    with OUT.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS)
        w.writeheader()
        w.writerows(r for r,_ in rows)
    print(f"Saved {len(rows)} anonymous derived records")
if __name__=="__main__":
    main()
