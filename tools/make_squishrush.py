"""Pictures for subata.com/squishrush: framed game screens, character cut-outs, icon and share card.
Usage: python3 make_squishrush.py <folder with cut/, shot/ and s2/>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
SRC=Path(sys.argv[1]); HOME=Path.home(); OUT=HOME/"Projects/subata-site/squishrush/img"; G=HOME/"Projects/squishies/Squishies/Assets.xcassets"
frame=Image.open(HOME/"Projects/likealog/design/site/phone-frame.webp").convert("RGBA"); W,H=frame.size
probe=frame.getchannel("A").point(lambda a:255 if a<128 else 0); ImageDraw.floodfill(probe,(W//2,H//2),128)
screen=probe.point(lambda v:255 if v==128 else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)); x0,y0,x1,y1=screen.getbbox()
def framed(p):
    s=Image.open(p).convert("RGBA"); sw,sh=x1-x0,y1-y0; k=max(sw/s.width,sh/s.height)
    s=s.resize((round(s.width*k),round(s.height*k)),Image.LANCZOS); l,t=(s.width-sw)//2,(s.height-sh)//2
    a=Image.new("RGBA",(W,H)); b=a.copy(); b.paste(s.crop((l,t,l+sw,t+sh)),(x0,y0)); a.paste(b,(0,0),screen)
    return Image.alpha_composite(a,frame)
shots={"play":"s2/fly5.62.png","home":"s2/luna1.png","book":"s2/book.png"}
for n,p in shots.items():
    f=framed(SRC/p).resize((640,round(H*640/W)),Image.LANCZOS); f.save(OUT/f"{n}.webp",quality=86,method=6); print(n,f.size)
for f in sorted((SRC/"cut").glob("line-*.png")):
    n=f.stem[5:]
    if n in("scoot","nimbus","bigblue"): continue      # Big Blue is a big pillow square in the game, not this round one
    a=Image.open(f).convert("RGBA"); a=a.crop(a.getbbox()); a.thumbnail((360,300),Image.LANCZOS); a.save(OUT/f"{n}.webp",quality=88,method=6); print(n,a.size)
w=Image.open(G/"Wordmark.imageset/wordmark.png").convert("RGBA"); w=w.crop(w.getbbox()); w.thumbnail((900,900),Image.LANCZOS); w.save(OUT/"wordmark.webp",quality=90,method=6); print("wordmark",w.size)
i=Image.open(G/"AppIcon.appiconset/icon.png").convert("RGB")
i.resize((180,180),Image.LANCZOS).save(OUT/"apple-touch-icon.png"); i.resize((256,256),Image.LANCZOS).save(OUT/"icon-256.png")
m=Image.new("L",(256,256),0); ImageDraw.Draw(m).rounded_rectangle((0,0,255,255),58,fill=255); r=i.resize((256,256),Image.LANCZOS).convert("RGBA"); r.putalpha(m); r.resize((64,64),Image.LANCZOS).save(OUT.parent/"favicon.png")
# share card
c=Image.new("RGB",(1200,630),(24,15,38)); g=Image.new("RGB",(1200,630),(92,44,120)); mk=Image.new("L",(1200,630),0); ImageDraw.Draw(mk).ellipse((250,-80,950,560),fill=170); c.paste(g,(0,0),mk.filter(ImageFilter.GaussianBlur(120)))
ww=w.copy(); ww.thumbnail((560,380),Image.LANCZOS); c.paste(ww,((1200-ww.width)//2,(630-ww.height)//2-10),ww)
for n,x,y,s,a in(("lunalab",70,60,210,-8),("kraken",60,350,240,6),("mona",905,50,230,8),("rawrbert",930,350,200,-8),("foamstar",300,455,135,-10),("jay",760,455,155,8),("clementine",310,25,110,10),("puddle",790,20,110,-6)):
    q=Image.open(SRC/f"cut/line-{n}.png").convert("RGBA"); q=q.crop(q.getbbox()); q.thumbnail((s,s),Image.LANCZOS); q=q.rotate(a,Image.BICUBIC,expand=True); c.paste(q,(x,y),q)
c.save(OUT/"og.jpg",quality=90)
