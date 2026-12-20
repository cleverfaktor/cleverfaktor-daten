#!/usr/bin/env python3
"""Titelbild Wochenbilanz. Aufruf: titelbild.py titel.json ausgabe.jpg"""
import sys,json,base64,html,pathlib,random
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).parent; e=html.escape; b64=lambda p:base64.b64encode((H/p).read_bytes()).decode()
d=json.load(open(sys.argv[1])); pos=d['trend']>=0
A,B=('#18e07a','#b4f02a') if pos else ('#ff2d47','#ff7a3c')
r=random.Random(11)
# Kerzenchart (Dekoration), Richtung folgt der Woche
import math
W=[(-30,770),(120,690),(230,735),(400,610),(520,660),(700,530),(800,560),(980,400)] if pos else [(-30,470),(120,560),(230,520),(400,640),(520,600),(700,675),(800,635),(975,725)]
def yy_(x):
    for (a,p),(b,q) in zip(W,W[1:]):
        if a<=x<=b: return p+(q-p)*(x-a)/(b-a)
    return W[-1][1]
c='';y=yy_(0)
for i in range(18):
    x=24+i*56; o=y; y=yy_(min(985,x+28))+r.uniform(-26,26); t,b=min(o,y),max(o,y)+8; k='#18e07a' if y<o else '#ff3b52'
    c+=f'<path d="M{x} {t-r.randint(16,50)}V{b+r.randint(16,50)}" stroke="{k}" stroke-width="4"/><rect x="{x-17}" y="{t:.0f}" width="34" height="{b-t:.0f}" rx="4" fill="{k}"/>'
L='M'+'L'.join(f'{x} {y}' for x,y in W)
# Skyline
sk='';x=-10
while x<1090:
    w=r.randint(46,96);h=r.randint(90,300); sk+=f'<rect x="{x}" y="{900-h}" width="{w}" height="{h}" fill="#0a1c33"/>'
    for yy in range(900-h+16,890,24):
        for xx in range(x+9,x+w-10,17):
            if r.random()<.33: sk+=f'<rect x="{xx}" y="{yy}" width="7" height="10" fill="{r.choice(["#39a8ff","#25dcc8","#ffe9a8"])}" opacity="{r.uniform(.25,.8):.2f}"/>'
    x+=w+r.randint(2,9)
w=math.atan2(W[-1][1]-W[-2][1],W[-1][0]-W[-2][0]); R=lambda u,v:f'{W[-1][0]+u*math.cos(w)-v*math.sin(w):.0f} {W[-1][1]+u*math.sin(w)+v*math.cos(w):.0f}'
ar=f'<path d="M{R(62,0)}L{R(-18,-46)}L{R(-18,46)}Z" fill="{B}" stroke="{B}" stroke-width="6" stroke-linejoin="round"/>'
svg=f'<svg viewBox="0 0 1080 900" style="position:absolute;left:0;top:585px;width:1080px"><defs><linearGradient id="g"><stop stop-color="#39a8ff"/><stop offset=".5" stop-color="{A}"/><stop offset="1" stop-color="{B}"/></linearGradient><filter id="b" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1300" height="1100"><feGaussianBlur stdDeviation="20"/></filter></defs>{sk}<g opacity=".5">{c}</g><path d="{L}" fill="none" stroke="url(#g)" stroke-width="30" filter="url(#b)"/><path d="{L}" fill="none" stroke="url(#g)" stroke-width="15" stroke-linejoin="round" stroke-linecap="round"/><g filter="url(#b)">{ar}</g>{ar}</svg>'
F={'w':'','g':'class=g','r':'class=r','b':'class=b'}
K=''.join(f'<div {F[f]}>{e(t)}</div>' for t,f in d['hook'])   # Zeilen: [Text, w|g|r|b]
css='''*{box-sizing:border-box;margin:0}body{width:1080px;height:1440px;position:relative;overflow:hidden;font-family:Poppins;color:#fff;background:radial-gradient(900px 620px at 75% 10%,#0f4077,transparent 70%),radial-gradient(900px 600px at 60% 62%,GLOW,transparent 70%),linear-gradient(#050b16,#061427 70%,#040812)}
.map{position:absolute;left:170px;top:0;width:880px;opacity:.36}.logo{position:absolute;left:22px;top:20px;width:176px}.wk{position:absolute;left:218px;top:186px;font-size:37px;font-weight:500}.wk b{font-weight:700}
h1{position:absolute;left:214px;top:30px;font:400 138px/1.06 Anton;text-transform:uppercase;white-space:nowrap;text-shadow:0 4px 18px #000a}h1 i{font-style:normal}h1 i,.b{background:linear-gradient(90deg,#39a8ff,#25dcc8 45%,#b4f02a);-webkit-background-clip:text;color:transparent;text-shadow:none!important}
.hook{position:absolute;left:46px;top:276px;font:400 200px/1.15 Anton;text-transform:uppercase;text-shadow:0 8px 34px #000d;width:max-content}.hook div{width:max-content}.g{color:#22e683;text-shadow:0 0 46px #18e07a99}.r{color:#ff3048;text-shadow:0 0 46px #ff304899}'''.replace('GLOW','#0b4a38' if pos else '#4a1020')
doc=f'<!doctype html><meta charset=utf-8><style>{css}</style><img class=map src="data:image/svg+xml;base64,{b64("map.svg")}">{svg}<img class=logo src="data:image/png;base64,{b64("logo.png")}"><div class=wk>für die Woche <b>{e(d["woche"])}</b></div><h1>Wochen<i>bilanz</i></h1><div class=hook>{K}</div>'
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1440}); g.set_content(doc); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300)
    g.evaluate("()=>{let h=document.querySelector('.hook'),k=215;h.style.fontSize=k+'px';while((h.scrollWidth>985||h.offsetHeight>870)&&k>90)h.style.fontSize=(--k)+'px'}")
    bad=g.evaluate("()=>{let r=document.querySelector('.hook').getBoundingClientRect();return r.right>1050||r.bottom>1170?['Hook zu lang']:[]}")
    g.screenshot(path=sys.argv[2],type='jpeg',quality=95); b.close()
print('FEHLER',bad) if bad else print('OK'); sys.exit(bool(bad))
