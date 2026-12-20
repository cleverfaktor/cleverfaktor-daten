#!/usr/bin/env python3
"""Weitere CleverFaktor-Beitragsvorlagen. Aufruf: vorlagen2.py daten2.json ausgabeordner"""
import sys,json,re,html,base64,pathlib,random
from playwright.sync_api import sync_playwright
H=pathlib.Path(__file__).parent; e=html.escape
src=(H/'render.py').read_text(); ns={'random':random}
exec(src[src.index('def candles'):src.index('Z=[(0')],ns)
css=re.search(r"css='''(.*?)'''",src,re.S).group(1)+'''
.box{border:3px solid transparent;border-radius:30px;background:linear-gradient(#081526,#050c18) padding-box,linear-gradient(115deg,#39a8ff,#25dcc8 50%,#b4f02a) border-box;box-shadow:0 0 28px #1f9dff55}
.q{flex:1;display:flex;align-items:center;padding:0 30px;gap:18px}.q .n{flex:1;min-width:0}.gr .n b{font-size:60px!important}.gr .n span{font-size:29px!important}.q .n b{display:block;font:400 50px/1.12 Anton;text-transform:uppercase;;white-space:nowrap}.q .n span{font-size:27px;color:#c9d5e3;white-space:nowrap}
.q svg.sp{width:210px;height:80px;flex:none;overflow:visible}.q .p{width:262px;text-align:right;flex:none}.q .p b{display:block;font-weight:700;font-size:37px;white-space:nowrap}.q .p span{font-size:27px;color:#c9d5e3;white-space:nowrap}
.chg{width:184px;flex:none;text-align:center;font:400 42px/1 Anton;padding:15px 0 14px;border-radius:16px;white-space:nowrap}.up{background:#0fbf62;box-shadow:0 0 22px #0fbf6277}.dn{background:#f0243c;box-shadow:0 0 22px #f0243c77}
.kat{font:400 54px/1.15 Anton;text-transform:uppercase;letter-spacing:.5px;margin:-4px 0 -4px 6px;align-self:flex-start;background:linear-gradient(90deg,#39a8ff,#25dcc8 50%,#b4f02a);-webkit-background-clip:text;color:transparent}.foot{font-size:25px;line-height:1.4;color:#c9d5e3;text-align:center;margin:-4px 0 -8px}.foot b{font-size:31px;font-weight:600;color:#fff}.ln small{font-size:27px;color:#c9d5e3;width:104px;text-align:right}.sec{font:400 46px/1 Anton;text-transform:uppercase;letter-spacing:.5px}
.c{flex:1;padding:16px 34px;display:flex;flex-direction:column}.ln{flex:1;display:flex;align-items:center;gap:20px;font-size:34px;border-top:2px solid #ffffff17}.ln time{width:150px!important;font-size:30px;color:#35c8ff}.ln span{flex:1;font-weight:600;white-space:nowrap}.ln b{font:400 40px Anton}
.txt2{font-size:33px;line-height:1.32;font-weight:500}.lab{display:inline-block;align-self:flex-start;font:400 36px/1 Anton;text-transform:uppercase;padding:10px 18px;border-radius:12px;background:#35c8ff;color:#04101c;margin-bottom:14px}
'''
b64=lambda p:base64.b64encode((H/p).read_bytes()).decode()
def ein(t): return f'<section class="box ein"><h3>CLEVER <i>EINGEORDNET</i></h3><p>{e(t)}</p></section>'
def chg(v): return f'<div class="chg {"up" if v>=0 else "dn"}">{("+" if round(v,1)>0 else "−" if round(v,1)<0 else "")+f"{abs(v):.1f}".replace(".",",")} %</div>'
def fuss(s): return f'<div class="foot"><b>{e(s["stand"])}</b><br>{e(s["fuss"])}</div>'
def kurs(s):
    b=f'<div class="kat">{e(s["kat"])}</div>' if s.get('kat') else ''
    for r in s['zeilen']:
        col='#4fb4ff'
        sp=f'<svg class="sp" viewBox="0 0 100 32" preserveAspectRatio="none"><polyline points="{r["sp"]}" fill="none" stroke="{col}" stroke-width="4" vector-effect="non-scaling-stroke" stroke-linejoin="round" style="filter:drop-shadow(0 0 6px {col})"/></svg>' if r.get('sp') else ''
        b+=f'<section class="box q {'gr' if len(s['zeilen'])<4 else ''}"><div class="n"><b>{e(r["name"])}</b><span>{e(r.get("sub",""))}</span></div>{sp}<div class="p"><b>{e(r["p1"])}</b><span>{e(r.get("p2",""))}</span></div>{chg(r["chg"])}</section>'
    return b+fuss(s)
def zins(s):
    W,H0=930,285; n=len(s['stufen']); lo,hi=1.8,s['stufen'][-1][1]; y=lambda v:H0-40-(v-lo)/(hi-lo)*(H0-110); w=W/n; pts=''; g=''
    for i,(l,v) in enumerate(s['stufen']):
        a=i*w; pts+=f'{"M" if not i else "L"}{a:.0f} {y(v):.0f}L{a+w:.0f} {y(v):.0f}'
        g+=f'<text x="{a+w/2:.0f}" y="{y(v)-18:.0f}" fill="#fff" font-family="Anton" font-size="44" text-anchor="middle">{str(f"{v:.2f}").replace(".",",")} %</text><text x="{a+w/2:.0f}" y="{H0-4}" fill="#c9d5e3" font-family="Poppins" font-weight="500" font-size="27" text-anchor="middle">{e(l)}</text>'
    ch=f'<svg viewBox="0 0 {W} {H0}" style="width:100%;margin-top:14px;overflow:visible"><defs><linearGradient id="l"><stop stop-color="#39a8ff"/><stop offset=".5" stop-color="#25dcc8"/><stop offset="1" stop-color="#b4f02a"/></linearGradient><linearGradient id="f" x2="0" y2="1"><stop stop-color="#25dcc8" stop-opacity=".35"/><stop offset="1" stop-color="#25dcc8" stop-opacity="0"/></linearGradient></defs><path d="{pts}L{W} {H0-40}L0 {H0-40}Z" fill="url(#f)"/><path d="{pts}" fill="none" stroke="url(#l)" stroke-width="9" stroke-linejoin="round" style="filter:drop-shadow(0 0 10px #25dcc8)"/>{g}</svg>'
    top=f'<section class="box" style="display:flex;align-items:center;padding:14px 34px;gap:30px;flex:none"><div style="font:400 156px/1.3 Anton;white-space:nowrap;text-shadow:0 0 40px #25dcc866">{e(s["wert"])}</div><div><div class="chg up" style="width:auto;padding:14px 24px;display:inline-block;font-size:36px;padding:14px 18px">{e(s["schritt"])}</div><div class="txt2" style="margin-top:16px">{e(s["sub"])}</div></div></section>'
    f=''.join(f'<div class="ln"><span style="flex:none;width:330px;color:#35c8ff">{e(a)}</span><span style="font-weight:600">{e(b)}</span></div>' for a,b in s['fakten'])
    return top+f'<section class="box" style="padding:22px 34px"><div class="sec">{e(s["chart"])}</div>{ch}</section><section class="box c" style="padding:8px 34px">{f}</section>'+ein(s['ein'])
def liste(s):
    b=''
    for t,h,z in s['teile']:
        r=''.join(f'<div class="ln"><time>{e(a)}</time><span>{e(n)}</span><b>{e(x)}</b><small>{e(o)}</small></div>' for a,n,x,o in z)
        b+=f'<section class="box c" style="flex:{len(z)+1.2};padding-bottom:6px"><div style="display:flex;align-items:baseline;gap:22px;padding-bottom:14px"><div class="sec">{e(t)}</div><div style="font-size:27px;color:#c9d5e3">{e(h)}</div></div>{r}</section>'
    return b+fuss(s)
def begriff(s):
    b=f'<section class="box" style="text-align:center;padding:4px 30px 20px"><div style="font:400 150px/1.1 Anton;background:linear-gradient(90deg,#39a8ff,#25dcc8 50%,#b4f02a);-webkit-background-clip:text;color:transparent">{e(s["wort"])}</div><div class="txt2" style="font-size:37px">{e(s["lang"])}</div></section>'
    for c,(t,x) in zip(('#3fa9ff','#25d5d0','#a8ec3a'),s['teile']): b+=f'<section class="box c" style="justify-content:center"><div class="lab" style="background:{c}">{e(t)}</div><div class="txt2">{e(x)}</div></section>'
    return b+(ein(s['ein']))
def quartal(s):
    b=''
    for z in s['firmen']:
        f=''.join(f'<div style="flex:1"><div style="font:400 58px/1.15 Anton;color:{c};white-space:nowrap">{e(v)}</div><div style="font-size:25px;color:#c9d5e3;white-space:nowrap">{e(k)}</div></div>' for k,v,c in z['werte'])
        b+=f'<section class="box c" style="justify-content:center;--c:{z["farbe"]}"><div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px"><h2 style="font-size:74px;line-height:1.1;margin:0">{e(z["name"])}</h2><span class="pill">{e(z["tag"])}</span></div><div style="display:flex;gap:24px">{f}</div></section>'
    return b+ein(s['ein'])
F=dict(kurs=kurs,zins=zins,liste=liste,begriff=begriff,quartal=quartal)
D=json.load(open(sys.argv[1])); O=pathlib.Path(sys.argv[2]); O.mkdir(exist_ok=True); fail=0
with sync_playwright() as p:
    br=p.chromium.launch(); g=br.new_page(viewport={'width':1080,'height':1440})
    for s in D:
        body=F[s['art']](s)
        if s.get('ein') and s['art']=='kurs': body+=ein(s['ein'])
        g.set_content(f'<!doctype html><meta charset=utf-8><style>{css}</style><img class=map src="data:image/svg+xml;base64,{b64("map.svg")}">{ns["candles"]()}<img class=logo src="data:image/png;base64,{b64("logo.png")}"><h1 id=t style="top:30px;right:auto;font-size:138px">{e(s["t1"])}<i>{e(s["t2"])}</i></h1><div class=sub>{e(s["sub1"])} <b>{e(s["sub2"])}</b></div><div class=termine><main>{body}</main></div>')
        g.evaluate('document.fonts.ready'); g.wait_for_timeout(250)
        g.evaluate('()=>{let w=t.getBoundingClientRect().width;if(w>830){let k=138*830/w;t.style.fontSize=k+"px";t.style.setProperty("top",(30+(138-k)*.55)+"px")}}')
        bad=g.evaluate('''()=>[...document.querySelectorAll('.box')].filter(x=>x.scrollHeight>x.clientHeight+1||x.scrollWidth>x.clientWidth+1||x.getBoundingClientRect().bottom>1425).map(x=>x.textContent.slice(0,50)).concat([...document.querySelectorAll('.n,.p,.ln,.ln span')].filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>'breit:'+x.textContent.slice(0,50)))''')
        if bad: fail=1; print('FEHLER',s['datei'],bad)
        g.screenshot(path=str(O/(s['datei']+'.jpg')),type='jpeg',quality=95)
    br.close()
sys.exit(fail)
