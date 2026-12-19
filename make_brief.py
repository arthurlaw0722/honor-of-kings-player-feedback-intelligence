"""Optional printable one-page executive brief (requires ReportLab)."""
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from build import ROOT, read_snapshot, summary

rows=read_snapshot(ROOT/'review_snapshot.csv')
s=summary(rows)
file=ROOT/'Honor-of-Kings-Player-Feedback.pdf'
p=canvas.Canvas(str(file), pagesize=A4)
p.setTitle('Honor of Kings | Player Feedback Brief')
w,h=A4
bg='#f4f3ec'; ink='#152527'; muted='#45615d'; accent='#2b7565'; line='#cad4cd'
def rect(x,y,width,height,c):
    p.setFillColor(colors.HexColor(c));p.rect(x,y,width,height,stroke=0,fill=1)
def label(x,y,t,c=ink,size=10,font='Helvetica'):
    p.setFillColor(colors.HexColor(c));p.setFont(font,size);p.drawString(x,y,t)
def para(y,t,size=11,c=ink):
    st=ParagraphStyle('Note',fontName='Helvetica',fontSize=size,leading=size*1.44,textColor=colors.HexColor(c))
    a=Paragraph(t,st);_,height=a.wrap(w-96,h);a.drawOn(p,48,y-height);return y-height
rect(0,0,w,h,bg);rect(48,h-44,w-96,2,accent)
label(48,779,'INDEPENDENT GAME ANALYTICS PILOT  /  18 DEC 2026',accent,10,'Courier-Bold')
label(48,724,'Honor of Kings',ink,43,'Times-Roman')
label(48,683,'Player Feedback Brief',ink,36,'Times-Roman')
para(659,'100 unique reviews from Apple’s US and UK storefronts. A pilot for distinguishing gameplay feedback from specific pricing or checkout problems.',12,muted)
rect(48,610,w-96,1,line)
label(48,581,'01   TOPIC SIGNALS',accent,10,'Courier-Bold')
for i,(topic,count) in enumerate(sorted(s['topics'].items(),key=lambda a:-a[1])):
    y=551-i*25
    label(48,y,topic,ink,11)
    rect(252,y+1,220,7,'#dce5df')
    rect(252,y+1,220*count/s['n'],7,accent)
    label(486,y,f'{count}/{s["n"]}',ink,10,'Courier')
para(425,'One review can match several topics. These counts are mentions, not confirmed defects or population-wide rates.',10,muted)
rect(48,384,w-96,1,line)
label(48,357,'02   WHAT TO INVESTIGATE',accent,10,'Courier-Bold')
para(337,'<b>Matchmaking:</b> Check rank gaps, queue type and suspected bot encounters against telemetry before proposing a fix.')
para(288,'<b>Commerce:</b> Manually checked 12 comments containing broad purchase-related terms. One reported a token top-up error and one explicitly complained about cosmetic prices. A complaint about price is not a failed transaction.')
rect(48,231,w-96,1,line)
label(48,204,'03   EVIDENCE & LIMITS',accent,10,'Courier-Bold')
para(183,'First 50 visible recent-feed entries per storefront, deduplicated by review ID. Topic rules are keyword-based; coverage differs by language, and the samples span different time periods. No spend, conversion or payment-channel data. No reviewer names or original text included.',10)
para(114,'Source: <link href="https://apps.apple.com/us/app/honor-of-kings/id1619254071" color="#2b7565"><u>US App Store</u></link> and <link href="https://apps.apple.com/gb/app/honor-of-kings/id1619254071" color="#2b7565"><u>UK App Store</u></link>. Unaffiliated with Tencent or the publisher.',10,muted)
p.showPage();p.save()
