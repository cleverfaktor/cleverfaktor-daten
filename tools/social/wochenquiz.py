"""Letzte Seite der Boersentermine: Hinweis aufs Wochenquiz (jede Woche gleich). Aufruf: wochenquiz.py daten.json ausgabe.jpg"""
import base64,sys,pathlib
H=pathlib.Path(__file__).parent
from playwright.sync_api import sync_playwright
b=lambda p:base64.b64encode((H/p).read_bytes()).decode()
G='background:linear-gradient(90deg,#39a8ff,#25dcc8 45%,#b4f02a);-webkit-background-clip:text;color:transparent'
css=f'''*{{margin:0;box-sizing:border-box}}body{{width:1080px;height:1440px;position:relative;overflow:hidden;font-family:Poppins;color:#fff;background:radial-gradient(900px 620px at 75% 10%,#0f4077,transparent 70%),radial-gradient(800px 700px at 50% 55%,#0b3d44,transparent 70%),linear-gradient(#050b16,#061427 70%,#040812)}}
.map{{position:absolute;left:170px;top:0;width:880px;opacity:.36}}.logo{{position:absolute;left:22px;top:20px;width:176px}}h1{{position:absolute;left:214px;top:30px;font:400 138px/1.06 Anton;text-transform:uppercase}}h1 i{{font-style:normal;{G}}}.wk{{position:absolute;left:218px;top:186px;font-size:37px;font-weight:500}}
.q{{position:absolute;left:46px;right:46px;text-align:center;font:400 112px/1.04 Anton;text-transform:uppercase;text-shadow:0 8px 30px #000d}}.q i{{font-style:normal;{G};text-shadow:none}}
.fx{{position:absolute;left:46px;right:46px;display:flex;justify-content:center;gap:16px}}.fx span{{padding:12px 26px;border-radius:40px;font-size:32px;font-weight:600;background:#0d2238;border:2px solid #25dcc855}}
.url{{position:absolute;left:50%;transform:translateX(-50%);bottom:70px;white-space:nowrap;padding:24px 48px;border-radius:80px;background:linear-gradient(90deg,#39a8ff,#25dcc8,#b4f02a);color:#04101c;font:700 50px Poppins;box-shadow:0 0 50px #25dcc8bb}}
.card{{border-radius:30px;border:3px solid transparent;background:linear-gradient(#081526f0,#050c18f0) padding-box,linear-gradient(115deg,#39a8ff,#25dcc8 50%,#b4f02a) border-box;box-shadow:0 0 40px #1f9dff55}}'''
_A='''<div class=q style="top:300px">Wie viele<br>schaffst <i>du?</i></div>
<div style="position:absolute;left:0;right:0;top:600px;display:flex;justify-content:center">
<div style="width:430px;height:430px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(#39a8ff,#25dcc8,#b4f02a,#39a8ff);padding:16px;box-shadow:0 0 80px #25dcc888">
<div style="width:100%;height:100%;border-radius:50%;background:radial-gradient(#0b2238,#050c18);display:grid;place-items:center;font:400 190px/1 Anton"><span><span style="color:#ffd21a;text-shadow:0 0 40px #ffc400">?</span><span style="color:#8aa0b8">/5</span></span></div></div></div>
<div class=fx style="top:1090px"><span>5 neue Fragen</span><span>ca. 2 Minuten</span><span>kostenlos</span></div>'''
opts=[('A','Kauf'),('B','Halten'),('C','Verkauf'),('D','Abwarten')]
B='''<div class=q style="top:285px;font-size:100px">Neues Wochenquiz!<br><span style="font-size:70px;line-height:1.1;display:block;margin-top:8px">Wie viele richtige Antworten<br>schaffst <i>du?</i></span></div>
<div class=card style="position:absolute;left:110px;right:110px;top:590px;padding:24px 40px 26px;transform:rotate(-2deg)">
<div style="display:flex;justify-content:space-between;font-size:30px;font-weight:600;color:#9fb3c8"><span>Frage 1 von 5</span><span style="color:#25dcc8">● ○ ○ ○ ○</span></div>
<div style="margin:16px 0 18px;font:400 58px/1.1 Anton;text-transform:uppercase;filter:blur(9px)">Geheime Frage dieser Woche</div>
'''+''.join(f'<div style="display:flex;align-items:center;gap:22px;margin-top:10px;padding:9px 24px;border-radius:20px;background:#0d2238;border:2px solid {"#22e683" if k=="B" else "#25dcc833"}"><b style="width:56px;height:56px;border-radius:50%;display:grid;place-items:center;font:400 34px Anton;background:linear-gradient(135deg,#39a8ff,#b4f02a);color:#04101c">{k}</b><span style="height:22px;flex:1;border-radius:11px;background:#284058"></span></div>' for k,_ in opts)+'''</div>
<div class=fx style="top:1172px"><span>5 neue Fragen</span><span>ca. 2 Minuten</span><span>kostenlos</span></div>'''
with sync_playwright() as p:
    br=p.chromium.launch();g=br.new_page(viewport={'width':1080,'height':1440})
    g.set_content(f'<!doctype html><meta charset=utf-8><style>{css}</style><img class=map src="data:image/svg+xml;base64,{b("map.svg")}"><img class=logo src="data:image/png;base64,{b("logo.png")}"><h1>Wochen<i>quiz</i></h1><div class=wk>jeden Sonntag neu · Finanzwissen</div>{B}<div class=url>cleverfaktor.de/wochenquiz</div>')
    g.evaluate('document.fonts.ready');g.wait_for_timeout(300);g.screenshot(path=sys.argv[2],type='jpeg',quality=93)
    br.close()
print('OK')
