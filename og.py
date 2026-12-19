from PIL import Image, ImageDraw, ImageFont
W,H=1200,630
img=Image.new("RGB",(W,H),(34,32,28))
d=ImageDraw.Draw(img)
# subtle bars motif
import random
random.seed(4)
for i in range(11):
    hgt=int(70+ (i/10)**2.2*260*random.uniform(.75,1.15))
    x=120+i*88
    col=(90,120,90) if i not in (9,10) else (168,72,47)
    d.rectangle([x,H-84-hgt,x+56,H-84],fill=col)
d.rectangle([60,54,W-60,56],fill=(217,209,191))
k=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",22)
d.text((72,76),"POIDH BOUNTY #1619  ·  AI AGENTS ON POIDH, 2026",font=k,fill=(232,150,110))
t=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",64)
d.text((66,128),"Agent words are a fashion.",font=t,fill=(244,238,224))
d.text((66,204),"Machine tempo is not.",font=t,fill=(232,150,110))
s=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",30)
d.text((72,322),"6,886 claims · 3 chains · 2026 to Dec 19",font=s,fill=(226,216,196))
d.text((72,372),"Agent-word claims: 25.4% in Nov → 11.2% in Dec.",font=s,fill=(226,216,196))
d.text((72,422),"High-tempo wallets: 35.6% in Dec — same band all year.",font=s,fill=(226,216,196))
sm=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",22)
d.text((72,H-56),"poidh.xyz/base/bounty/1619  ·  github.com/jonny898989/poidh-1619-study",font=sm,fill=(190,182,166))
img.save("out/site/og.png")
print("og saved")
