"""Build an offline report. Raw review text is read only during snapshot generation."""
import argparse, csv, html, json, re
from hashlib import sha256
from collections import Counter
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOPICS = {
    'Matchmaking': r'match[ -]?making|\bsbmm\b|\belo\b|\bbots?\b|匹配|機器人|机器人',
    'Connectivity': r'\blagg?(?:ing|y)?\b|\bping\b|latency|disconnect|延迟|延遲|断线|斷線',
    'Conduct / reporting': r'\bafk\b|troll|\bgrief|\btoxic|report(?:ing|ed|s)?\b|cheat|举报|舉報|挂机|掛機',
    'Balance': r'\b(?:nerf|buff|overpowered|unbalanced)\w*\b|hero balance|角色平衡',
    'Appearance / events': r'\bskins?\b|\bevents?\b|cosmetic|皮肤|皮膚|活动|活動',
}
MARKETS = {'us': 'US', 'gb': 'UK'}
FROZEN_SHA256 = {'us': '4eb63dcf375e58ee1d5fe9c60916a7570c1e243879bd1dc7655f55924436b428', 'gb': '1cf62c013a130d8a7377c0ff88ea32f52625de1efcb9dd9a46cbdc38b16f0bc0'}
# Human-readable manual spot coding for commerce candidates, by frozen feed position.
# A complaint about price is distinct from a problem executing a transaction.
AUDIT = {
 ('us',5): ('General criticism', 'Uses a broad monetisation accusation without identifying a transaction.'),
 ('us',12): ('General criticism', 'Warns against spending but gives no price or purchase mechanism.'),
 ('us',15): ('Spending mentioned', 'Mentions buying cosmetics while describing dissatisfaction with ranked play.'),
 ('us',21): ('Spending mentioned', 'Mentions past spending to contextualise dissatisfaction with ranked matches.'),
 ('us',26): ('Free content', 'Praises cosmetic rewards available for free.'),
 ('us',35): ('Payment friction', 'Reports an error topping up tokens; does not name a payment method.'),
 ('gb',5): ('General criticism', 'Warns against spending, with the detailed complaint about matchmaking.'),
 ('gb',10): ('Price / value', 'Likes the cosmetic items but considers them expensive.'),
 ('gb',18): ('Not commerce', 'Money refers to resources gained within a match, not a real-money purchase.'),
 ('gb',27): ('General criticism', 'Broad monetisation language without a separate, concrete transaction claim.'),
 ('gb',40): ('Reward friction', 'Would rather buy the reward directly than complete a time-intensive event.'),
 ('gb',47): ('General criticism', 'Discourages spending but the detailed account concerns ranked play/reporting.'),
}
CANDIDATE = re.compile(r'pay|charg|bought|purchas|price|\$|cost|refund|token|gacha|expensive|spend|money|skin|課金|氪金|付費|充值|皮肤|皮膚|dinheiro|preço|pagar',re.I)
FIELDS = ('review_key','storefront','review_updated','rating','topic_signals','commerce_audit','audit_note')

def snapshot(folder):
    seen, rows = set(), []
    for market, label in MARKETS.items():
        raw = (folder/f'hok-{market}.json').read_bytes()
        if sha256(raw).hexdigest() != FROZEN_SHA256[market]:
            raise ValueError('Not the original frozen feed; annotate a new sample before using it.')
        feed = json.loads(raw)['feed']['entry']
        if len(feed) != 50:
            raise ValueError('Expected exactly 50 entries in the frozen feed for '+market)
        for i, entry in enumerate(feed,1):
            field = lambda name: entry[name]['label']
            key = field('id')
            if key in seen:
                continue
            seen.add(key)
            content = field('title')+'. '+field('content')
            if bool(CANDIDATE.search(content)) != ((market,i) in AUDIT):
                raise ValueError('Frozen feed changed; commerce annotations would no longer align.')
            tags = [name for name,pat in TOPICS.items() if re.search(pat,content,re.I)]
            audit,note = AUDIT.get((market,i),('',''))
            rows.append(dict(zip(FIELDS,(f'{label}-{i:02}',label,datetime.fromisoformat(field('updated')).date().isoformat(),int(field('im:rating')),'|'.join(tags),audit,note))))
    return rows

def read_snapshot(path):
    with path.open(newline='',encoding='utf-8') as fh:
        rows=list(csv.DictReader(fh))
    if not rows or set(rows[0])!=set(FIELDS):
        raise ValueError('Unexpected snapshot format')
    known = set()
    for row in rows:
        if row['review_key'] in known:
            raise ValueError('Duplicate review key')
        known.add(row['review_key'])
        row['rating']=int(row['rating'])
        date.fromisoformat(row['review_updated'])
        if row['rating'] not in range(1,6) or row['storefront'] not in MARKETS.values():
            raise ValueError('Invalid rating or storefront')
        if not set(filter(None,row['topic_signals'].split('|'))) <= TOPICS.keys():
            raise ValueError('Unknown topic')
    return rows

def summary(rows):
    topics=Counter(t for r in rows for t in set(r['topic_signals'].split('|')) if t)
    return {'n':len(rows),'topics':dict(topics),'low':sum(r['rating']<=2 for r in rows),
            'audited':sum(bool(r['commerce_audit']) for r in rows)}

def render(rows):
    esc=html.escape
    by=[(m,[r for r in rows if r['storefront']==m]) for m in MARKETS.values()]
    total=summary(rows); audits=[r for r in rows if r['commerce_audit']]
    bar=lambda n,den: f'<div class="track"><i style="width:{100*n/den:.1f}%"></i></div>'
    groups=''
    for name, group in [('Combined',rows)]+by:
        if not group:
            continue
        nums=summary(group)
        groups+=f'<section class="pane" data-panel="{name}" {"hidden" if name!="Combined" else ""}><p class="dim">{len(group)} reviews · {min(r["review_updated"] for r in group)} to {max(r["review_updated"] for r in group)} · {nums["low"]} rated 1–2 stars</p>'
        for topic,num in sorted(((t,nums['topics'].get(t,0)) for t in TOPICS),key=lambda x:(-x[1],x[0])):
            groups+=f'<div class="row"><span>{esc(topic)}</span>{bar(num,len(group))}<strong>{num}/{len(group)}</strong></div>'
        groups+='</section>'
    audit_rows=''.join(f'<tr><td>{esc(r["review_key"])}</td><td>{esc(r["commerce_audit"])}</td><td>{esc(r["audit_note"])}</td></tr>' for r in audits)
    totals=Counter(r['commerce_audit'] for r in audits)
    first=max(total['topics'],key=total['topics'].get)
    return (ROOT/'template.html').read_text().replace('@@N@@',str(total['n'])).replace('@@GROUPS@@',groups).replace('@@AUDIT@@',audit_rows).replace('@@AUDIT_N@@',str(len(audits))).replace('@@TOP@@',f'{first} ({total["topics"][first]}/{len(rows)})').replace('@@PAY@@',str(totals['Payment friction'])).replace('@@PRICE@@',str(totals['Price / value']))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--frozen-feeds',type=Path,help='Optional folder containing the two original private snapshots. Omit to use included derived CSV.')
    args=p.parse_args()
    path=ROOT/'review_snapshot.csv'
    if args.frozen_feeds:
        rows=snapshot(args.frozen_feeds)
        with path.open('w',newline='',encoding='utf-8') as fh:
            writer=csv.DictWriter(fh,FIELDS)
            writer.writeheader();writer.writerows(rows)
    rows=read_snapshot(path)
    (ROOT/'Honor-of-Kings-Player-Feedback.html').write_text(render(rows),encoding='utf-8')
    print(summary(rows))
    for name in MARKETS.values():
        print(name,summary([r for r in rows if r['storefront']==name]))

if __name__=='__main__':
    main()
