#!/usr/bin/env python3
"""CleverFaktor-Beitragsvorlagen 1080x1440. Aufruf: render.py daten.json ausgabe.jpg"""
import sys,json,math,random,base64,html,pathlib
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).parent; e=html.escape
d=json.load(open(sys.argv[1])); out=sys.argv[2]
b64=lambda p:base64.b64encode((H/p).read_bytes()).decode()
def candles():
    r=random.Random(7); y=210; s=''
    for i in range(15):
        o=y; y=max(50,min(250,y-r.randint(-28,48))); x=12+i*25; a,b=min(o,y),max(o,y)+8
        s+=f'<path d="M{x} {a-18}V{b+18}" stroke="#4fb4ff" stroke-width="2"/><rect x="{x-6}" y="{a}" width="12" height="{b-a}" fill="#4fb4ff"/>'
    return f'<svg class="candles" viewBox="0 0 390 300">{s}</svg>'
Z=[(0,25,'#ff4545'),(25,45,'#ff9d3c'),(45,55,'#ffd83d'),(55,75,'#9fe83a'),(75,100,'#22d37a')]
def zone(v): return next((c for a,b,c in Z if v<b),Z[-1][2])
def gauge(v):
    P=lambda p,r:(250-r*math.cos(math.pi*p/100),250-r*math.sin(math.pi*p/100)); s=''
    for a,b,c in Z:
        x,y=P(a+.7,200);X,Y=P(b-.7,200); on=a<=v<b or (b==100 and v==100)
        s+=f'<path d="M{x:.1f} {y:.1f}A200 200 0 0 1 {X:.1f} {Y:.1f}" fill="none" stroke="{c}" stroke-width="{52 if on else 38}" opacity="{1 if on else .42}" {'filter="url(#g)"' if on else ""} />'
    x,y=P(v,158); a=math.pi*v/100; dx,dy=9*math.sin(a),-9*math.cos(a)
    s+=f'<path d="M{250+dx:.1f} {250+dy:.1f}L{x:.1f} {y:.1f}L{250-dx:.1f} {250-dy:.1f}Z" fill="#fff"/><circle cx="250" cy="250" r="17" fill="#fff"/><circle cx="250" cy="250" r="7" fill="#07111f"/>'
    s+='<text x="50" y="292" class="t">0</text><text x="450" y="292" class="t">100</text>'
    return f'<svg class="gauge" viewBox="0 10 500 295"><defs><filter id="g" filterUnits="userSpaceOnUse" x="-50" y="-50" width="600" height="400"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>{s}</svg>'
S=[(0,(255,23,48)),(25,(255,52,40)),(42,(255,122,0)),(50,(255,214,0)),(58,(214,236,0)),(75,(92,226,50)),(100,(0,208,92))]
def farbe(v):
    for (a,x),(b,y) in zip(S,S[1:]):
        if v<=b: return '#%02x%02x%02x'%tuple(round(p+(q-p)*(v-a)/(b-a)) for p,q in zip(x,y))
def ring(v):
    P=lambda p,r:(300-r*math.cos(math.pi*(p*1.3-15)/100),290-r*math.sin(math.pi*(p*1.3-15)/100))
    def seg(a,b,c,w,o=1,r=232):
        x,y=P(a,r);X,Y=P(b,r); return f'<path d="M{x:.2f} {y:.2f}A{r} {r} 0 0 1 {X:.2f} {Y:.2f}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}"/>'
    n=200; st=100/n
    dim=''.join(seg(i*st,min(100,(i+1)*st+.15),farbe((i+.5)*st),34) for i in range(n))
    lit=''.join(seg(i*st,min(v,(i+1)*st+.15),farbe((i+.5)*st),34) for i in range(n) if i*st<v)
    tk=''.join(f'<line x1="{P(p,196)[0]:.1f}" y1="{P(p,196)[1]:.1f}" x2="{P(p,186 if p%25 else 178)[0]:.1f}" y2="{P(p,186 if p%25 else 178)[1]:.1f}" stroke="#fff" stroke-width="3" opacity="{.28 if p%25 else .7}"/>' for p in range(0,101,5))
    cap=lambda p,c:f'<circle cx="{P(p,232)[0]:.1f}" cy="{P(p,232)[1]:.1f}" r="17" fill="{c}"/>'
    x,y=P(v,232); c=farbe(v)
    return f'<svg class="ring" viewBox="0 20 600 400"><defs><filter id="g" filterUnits="userSpaceOnUse" x="-60" y="-60" width="720" height="560"><feGaussianBlur stdDeviation="16"/></filter></defs><g opacity=".36">{cap(100,farbe(100))}{dim}</g><g filter="url(#g)" opacity=".95">{cap(0,farbe(0))}{lit}</g>{cap(0,farbe(0))}{lit}{tk}<circle cx="{x:.1f}" cy="{y:.1f}" r="40" fill="{c}" opacity=".75" filter="url(#g)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="28" fill="#fff"/><circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="{c}"/><text x="300" y="338" class="num">{v}</text><text x="178" y="396" class="t">0</text><text x="422" y="396" class="t">100</text></svg>'
if d['typ']=='feargreed':
    body=''
    for m in d['maerkte']:
        c=farbe(m['wert'])
        h=''.join(f'<div class="row"><span>{e(k)}</span><b>{v}</b><div class="bar"><i style="width:{max(v,4)}%;background:linear-gradient(90deg,{farbe(0)},{farbe(v)});box-shadow:0 0 14px {farbe(v)}"></i></div></div>' for k,v in m['verlauf'])
        body+=f'<section class="fgn" style="--c:{c}"><div class="l">{ring(m["wert"])}</div><div class="r"><h2>{e(m["name"])}</h2><div class="rat">{e(m["stufe"])}</div>{h}<div class="std">Stand: {e(m["stand"])}</div></div></section>'
    body+=f'<section class="fgn ein"><h3>CLEVER <i>EINGEORDNET</i></h3><p>{e(d["einordnung"])}</p></section>'
else:
    C=['#3fa9ff','#25d5d0','#4fe08a','#a8ec3a','#ffd23d']; body=''
    ic=lambda n:(H/'icons'/f'{n}.svg').read_text()
    fl=lambda n,r='1x1':'data:image/svg+xml;base64,'+b64(f'flags/{r}/{n}.svg')
    def badge(l): return f'<img src="{fl(l)}">' if len(l)==2 else f'<div class="ico">{ic(l)}</div>'
    if d['typ']=='termine1':
        for t in d['top']:
            body+=f'<section class="card top" style="--c:{t["farbe"]}"><img class="bgf" src="{fl(t["land"],"4x3")}"><div class="shade"></div><div class="tx"><div class="pill">{e(t["wann"])}</div><h2>{e(t["titel"])}</h2><p>{e(t["text"])}</p></div><div class="orb">{ic(t["icon"])}</div></section>'
    else:
        for c,t in zip(C,d['tage']):
            rows=''.join(f'<div class="ev">{badge(l)}<time class="{'' if ':' in z else 'txt'}">{e(z)}</time><span class="{"w" if w else ""}">{e(x)}</span></div>' for l,z,x,w in t['termine'])
            body+=f'<section class="card day" style="--c:{c};flex:{len(t["termine"])+.9}"><div class="d"><b>{e(t["tag"])}</b><span>{e(t["datum"])}</span></div><div class="evs">{rows}</div></section>'
css='''*{box-sizing:border-box;margin:0}body{width:1080px;height:1440px;font-family:Poppins;color:#fff;background:radial-gradient(900px 600px at 80% 0,#0d3563 0,transparent 70%),radial-gradient(900px 700px at 0 100%,#06383f 0,transparent 70%),#050b16;position:relative;overflow:hidden}
.map{position:absolute;left:190px;top:-10px;width:700px;opacity:.38}.candles{position:absolute;right:-6px;top:40px;width:330px;opacity:.5;filter:drop-shadow(0 0 8px #2f9bff)}
.logo{position:absolute;left:22px;top:20px;width:176px}.date{position:absolute;right:36px;top:26px;font-weight:500;font-size:28px}
h1{position:absolute;left:214px;right:36px;top:84px;font:400 104px/1.06 Anton;text-transform:uppercase;text-shadow:0 4px 18px #000a;white-space:nowrap}
h1 i,h3 i{font-style:normal;background:linear-gradient(90deg,#39a8ff,#25dcc8 45%,#b4f02a);-webkit-background-clip:text;color:transparent;text-shadow:none}
main{position:absolute;left:28px;right:28px;top:232px;bottom:30px;display:flex;flex-direction:column;gap:18px}
.card{border:3px solid var(--c);border-radius:26px;background:linear-gradient(120deg,color-mix(in srgb,var(--c) 13%,#060d19),#060d19ee 55%);box-shadow:0 0 22px color-mix(in srgb,var(--c) 45%,transparent),inset 0 0 26px color-mix(in srgb,var(--c) 10%,transparent)}
h2{font:400 46px Anton;text-transform:uppercase;letter-spacing:.5px}.t{fill:#c3d0e0;font:600 25px Poppins;text-anchor:middle}
.fgn{position:relative;border:3px solid transparent;border-radius:34px;background:linear-gradient(#071222,#050c18) padding-box,linear-gradient(115deg,#39a8ff,#25dcc8 50%,#b4f02a) border-box;box-shadow:0 0 30px #1f9dff55}
.fgn:not(.ein){flex:1;display:flex;align-items:center;padding:14px 40px 14px 22px;gap:30px;background:radial-gradient(430px 330px at 29% 62%,#1c62b066,transparent 72%) padding-box,linear-gradient(#081526,#050c18) padding-box,linear-gradient(115deg,#39a8ff,#25dcc8 50%,#b4f02a) border-box}
.l{width:560px;flex:none}.ring{display:block;width:100%;overflow:visible}.num{font:400 212px Anton;fill:#fff;text-anchor:middle}
.r{flex:1}.r h2{font-size:49px;white-space:nowrap}.rat{display:inline-block;margin:8px 0 10px;padding:9px 20px 8px;border-radius:14px;background:var(--c);box-shadow:0 0 26px color-mix(in srgb,var(--c) 65%,transparent);color:#fff;font:400 37px/1.1 Anton;text-transform:uppercase;text-shadow:0 2px 5px #0007;white-space:nowrap}
.row{display:grid;grid-template-columns:1fr auto;align-items:baseline;margin-top:9px}.row span{font-size:27px;font-weight:500;color:#dbe6f2}.row b{font:400 38px/1.15 Anton}.bar{grid-column:1/3;height:11px;border-radius:9px;background:#ffffff1c;margin-top:4px}.bar i{display:block;height:100%;border-radius:9px}
.std{margin-top:16px;font-size:24px;font-weight:600;color:#fff;white-space:nowrap}.ein{padding:22px 36px 24px}.ein h3{font:400 42px Anton}.ein p{font-weight:500;font-size:31px;line-height:1.36;margin-top:8px}
.big{font-size:138px!important;top:30px!important}.sub{position:absolute;left:218px;top:186px;font-size:37px;font-weight:500}.sub b{font-weight:700}.termine main{top:262px}
.top{flex:1;position:relative;overflow:hidden;display:flex;align-items:center}.bgf{position:absolute;right:0;top:0;height:100%;width:52%;object-fit:cover;opacity:.62}.shade{position:absolute;inset:0;background:linear-gradient(90deg,#060d19 49%,#060d19cc 66%,#060d1955 100%)}
.tx{position:relative;width:720px;padding-left:34px}.pill{display:inline-block;background:var(--c);color:#04101c;font-weight:700;font-size:28px;line-height:1;padding:10px 18px 9px;border-radius:12px}.top h2{font-size:60px;line-height:1.1;margin:14px 0 6px;white-space:nowrap}.tx p{font-size:31px;line-height:1.3;font-weight:500}
.orb{position:absolute;right:52px;width:190px;height:190px;border-radius:50%;border:4px solid var(--c);background:radial-gradient(circle at 50% 35%,color-mix(in srgb,var(--c) 38%,#071425),#050c18 78%);box-shadow:0 0 44px color-mix(in srgb,var(--c) 75%,transparent),inset 0 0 26px color-mix(in srgb,var(--c) 45%,transparent);display:grid;place-items:center;color:#fff}.orb svg{width:104px;height:104px;stroke-width:1.7;filter:drop-shadow(0 0 9px var(--c))}
.day{display:flex;align-items:center}.d{width:158px;flex:none;text-align:center;border-right:2px solid color-mix(in srgb,var(--c) 50%,transparent)}.d b{display:block;font:400 76px/1.1 Anton;color:var(--c)}.d span{font-weight:600;font-size:29px}
.evs{flex:1;padding:0 20px 0 26px;display:flex;flex-direction:column;gap:13px}.ev{display:flex;gap:16px;align-items:center;font-size:31px;line-height:1.2;font-weight:400;white-space:nowrap}.ev .w{font-weight:700}.ev img,.ico{width:40px;height:40px;border-radius:50%;flex:none;box-shadow:0 0 0 2px #ffffff55}.ico{display:grid;place-items:center;background:#f7931a}.ico svg{width:27px}time.txt{font-size:23px}time{width:108px;flex:none;color:var(--c);font-weight:700;font-size:30px}'''
T=d['typ']!='feargreed'
kopf=f'<div class=sub>für die Woche <b>{e(d["datum"])}</b></div>' if T else f'<div class=date>{e(d["datum"])}</div>'
doc=f'<!doctype html><meta charset=utf-8><style>{css}</style><img class=map src="data:image/svg+xml;base64,{b64("map.svg")}">{candles()}<img class=logo src="data:image/png;base64,{b64("logo.png")}">{kopf}<h1 class="{'big' if T else ''}">{e(d["titel"][0])}<i>{e(d["titel"][1])}</i></h1><div class="{"termine" if T else ""}"><main>{body}</main></div>'
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={'width':1080,'height':1440}); g.set_content(doc); g.evaluate('document.fonts.ready'); g.wait_for_timeout(300)
    bad=g.evaluate('''()=>[...document.querySelectorAll('h1,.card,.fgn,.std,.r h2,.rat,.ev span,.row,.ein p')].filter(x=>{let r=x.getBoundingClientRect();return x.scrollWidth>x.clientWidth+1&&x.clientWidth||r.right>1080||r.bottom>1420}).map(x=>x.className+':'+x.textContent.slice(0,40)).concat([...document.querySelectorAll('.card,.fgn')].filter(x=>x.scrollHeight>x.clientHeight+1).map(x=>'hoch:'+x.textContent.slice(0,40)))''')
    g.screenshot(path=out,type='jpeg',quality=95); b.close()
print('FEHLER Überlauf: '+str(bad) if bad else 'OK '+out); sys.exit(bool(bad))
