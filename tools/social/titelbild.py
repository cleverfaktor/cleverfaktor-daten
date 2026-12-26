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
# Neutraler Dauer-Hintergrund: gruener und roter Pfeil, unabhaengig von der Woche
def linie(P,A,B,gid):
    L='M'+'L'.join(f'{x} {y}' for x,y in P); w=math.atan2(P[-1][1]-P[-2][1],P[-1][0]-P[-2][0])
    R=lambda u,v:f'{P[-1][0]+u*math.cos(w)-v*math.sin(w):.0f} {P[-1][1]+u*math.sin(w)+v*math.cos(w):.0f}'
    ar=f'<path d="M{R(62,0)}L{R(-18,-46)}L{R(-18,46)}Z" fill="{B}" stroke="{B}" stroke-width="6" stroke-linejoin="round"/>'
    return f'<linearGradient id="{gid}"><stop stop-color="{A}" stop-opacity=".5"/><stop offset="1" stop-color="{B}"/></linearGradient><path d="{L}" fill="none" stroke="url(#{gid})" stroke-width="30" filter="url(#b)"/><path d="{L}" fill="none" stroke="url(#{gid})" stroke-width="15" stroke-linejoin="round" stroke-linecap="round"/><g filter="url(#b)">{ar}</g>{ar}'
UP=[(-30,760),(130,680),(250,720),(410,590),(530,640),(700,500),(810,535),(975,380)]
DN=[(-30,300),(110,380),(220,345),(340,470),(450,440),(560,600)]
c='';rr=random.Random(5)
for i in range(18):
    x=24+i*56; t=rr.randint(380,700); h=rr.randint(40,120); k=rr.choice(['#18e07a','#ff3b52'])
    c+=f'<path d="M{x} {t-rr.randint(16,40)}V{t+h+rr.randint(16,40)}" stroke="{k}" stroke-width="4"/><rect x="{x-17}" y="{t}" width="34" height="{h}" rx="4" fill="{k}"/>'
svg=f'<svg viewBox="0 0 1080 900" style="position:absolute;left:0;top:585px;width:1080px"><defs><filter id="b" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1300" height="1100"><feGaussianBlur stdDeviation="20"/></filter></defs>{sk}<g opacity=".45">{c}</g>'+'<defs></defs>'+'</svg>'
F={'w':'','g':'class=g','r':'class=r','b':'class=b'}
ic=lambda n:(H/'icons'/f'{n}.svg').read_text()
T=[('chart-line','Indizes & ETF'),('building-2','Aktien'),('bitcoin','Krypto')]+([('receipt-text','Quartalszahlen')] if d.get('quartal') else [])
K=''.join(f'<div class="it{" w" if len(T)==3 and i==2 else ""}"><span>{ic(n)}</span><b>{e(t)}</b></div>' for i,(n,t) in enumerate(T))
css='''*{box-sizing:border-box;margin:0}body{width:1080px;height:1440px;position:relative;overflow:hidden;font-family:Poppins;color:#fff;background:radial-gradient(900px 620px at 75% 10%,#0f4077,transparent 70%),radial-gradient(900px 600px at 60% 62%,GLOW,transparent 70%),linear-gradient(#050b16,#061427 70%,#040812)}
.map{position:absolute;left:170px;top:0;width:880px;opacity:.36}.logo{position:absolute;left:22px;top:20px;width:176px}.wk{position:absolute;left:218px;top:186px;font-size:37px;font-weight:500}.wk b{font-weight:700}
h1{position:absolute;left:214px;top:30px;font:400 138px/1.06 Anton;text-transform:uppercase;white-space:nowrap;text-shadow:0 4px 18px #000a}h1 i{font-style:normal}h1 i,.b{background:linear-gradient(90deg,#39a8ff,#25dcc8 45%,#b4f02a);-webkit-background-clip:text;color:transparent;text-shadow:none!important}
.inh{position:absolute;left:46px;right:46px;top:282px}.q{font:400 122px/1.08 Anton;text-transform:uppercase;text-shadow:0 8px 30px #000d}.sz{font-size:38px;line-height:1.35;font-weight:500;color:#fff;margin-top:14px;font-weight:600;font-size:42px;text-shadow:0 3px 14px #000c}
.its{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:34px}.it{display:flex;align-items:center;gap:20px;padding:20px 24px;border-radius:26px;border:3px solid transparent;background:linear-gradient(#071222eb,#050c18eb) padding-box,linear-gradient(115deg,#39a8ff,#25dcc8 50%,#b4f02a) border-box;box-shadow:0 0 26px #1f9dff44}.it.w{grid-column:1/3;justify-self:center;width:calc(50% - 10px)}.hk{position:absolute;left:46px;right:46px;top:770px;padding:30px 40px 34px;border-radius:34px;text-align:center;border:3px solid transparent;background:linear-gradient(#071528c4,#040b17c4) padding-box,linear-gradient(115deg,#39a8ff,#25dcc8 50%,#b4f02a) border-box;box-shadow:0 0 60px #25dcc866,inset 0 0 40px #25dcc822;transform:rotate(-1.5deg)}
.hk .w3{font:400 108px/1.02 Anton;text-transform:uppercase;letter-spacing:2px;white-space:nowrap;display:flex;flex-direction:column;align-items:flex-start;gap:8px;padding-left:60px}.rw{display:flex;align-items:center;gap:30px}.ic{width:104px;height:104px;border-radius:50%;display:grid;place-items:center;border:4px solid currentColor;box-shadow:0 0 30px currentColor,inset 0 0 20px currentColor;text-shadow:none}.ic svg{width:62px;height:62px;stroke:currentColor;stroke-width:2.6;filter:drop-shadow(0 0 8px currentColor)}.hk .w3 i{font-style:normal;margin:0 6px}.gw{color:#22ea84;text-shadow:0 0 26px #18e07acc}.vl{color:#ff3550;text-shadow:0 0 26px #ff2d47cc}.st{color:#ffd21a;text-shadow:0 0 26px #ffc400cc}.dot{color:#5d6f86}
.hk .sub{display:inline-block;margin-top:22px;font-size:40px;font-weight:700;padding:6px 22px;border-radius:14px;background:linear-gradient(90deg,#39a8ff33,#b4f02a33);color:#fff}
.sw{position:absolute;right:40px;bottom:46px;display:flex;align-items:center;gap:18px;padding:20px 34px;border-radius:70px;background:linear-gradient(90deg,#39a8ff,#25dcc8,#b4f02a);color:#04101c;font:400 52px Anton;text-transform:uppercase;box-shadow:0 0 46px #25dcc8bb}.sw svg{width:52px;height:52px}
.it span{width:74px;height:74px;flex:none;border-radius:50%;display:grid;place-items:center;background:radial-gradient(circle at 50% 35%,#0f4a5c,#06101e 80%);box-shadow:0 0 22px #25dcc866}.it svg{width:42px;height:42px;stroke:#5fe3d0;stroke-width:2;filter:drop-shadow(0 0 6px #25dcc8)}.it b{font:400 46px/1.1 Anton;text-transform:uppercase;white-space:nowrap}'''.replace('GLOW','#0b3d48')
doc=f'<!doctype html><meta charset=utf-8><style>{css}</style><img class=map src="data:image/svg+xml;base64,{b64("map.svg")}">{svg}<img class=logo src="data:image/png;base64,{b64("logo.png")}"><div class=wk>für die Woche <b>{e(d["woche"])}</b></div><h1>Wochen<i>bilanz</i></h1><div class=inh><div class=q>Wie lief die Woche?</div><div class=its>{K}</div></div><div class=hk><div class=w3><div class=rw><span class="ic gw"><svg viewBox="0 0 24 24" fill=none stroke=currentColor stroke-width=2.6 stroke-linecap=round stroke-linejoin=round><path d="M22 7l-8.5 8.5-5-5L2 17"/><path d="M16 7h6v6"/></svg></span><span class=gw>Gewinner</span></div><div class=rw><span class="ic vl"><svg viewBox="0 0 24 24" fill=none stroke=currentColor stroke-width=2.6 stroke-linecap=round stroke-linejoin=round><path d="M22 17l-8.5-8.5-5 5L2 7"/><path d="M16 17h6v-6"/></svg></span><span class=vl>Verlierer</span></div><div class=rw><span class="ic st">'+ic('gauge')+'</span><span class=st>Stimmung</span></div></div><div class=sub>alles auf den nächsten Folien</div></div><div class=sw>Jetzt swipen <svg viewBox="0 0 24 24" fill=none stroke=#04101c stroke-width=3 stroke-linecap=round stroke-linejoin=round><path d="M5 12h14M13 6l6 6-6 6"/></svg></div>'
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1440}); g.set_content(doc); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300)
    bad=g.evaluate("()=>{let r=document.querySelector('.its').getBoundingClientRect();return [...document.querySelectorAll('.it b,.q,.w3')].some(x=>x.scrollWidth>x.clientWidth+1)||r.bottom>document.querySelector('.hk').getBoundingClientRect().top-20?['Titelbild: Text zu lang']:[]}")
    g.screenshot(path=sys.argv[2],type='jpeg',quality=95); b.close()
print('FEHLER',bad) if bad else print('OK'); sys.exit(bool(bad))
