#!/usr/bin/env python3
"""CleverFaktor-Wochenendposts (Instagram/TikTok). Nur Standardbibliothek + playwright.
  wochenende.py fakten                      -> Zahlen der Woche fuer Hook, Texte und Caption anzeigen
  wochenende.py bilanz  texte.json  ordner  -> Seiten der Wochenbilanz + neue-basis.json
  wochenende.py dividenden JJJJ-MM-TT       -> Kandidaten der Woche ab diesem Montag
  wochenende.py termine termine.json ordner -> Seiten der Boersentermine
Bricht mit Fehler ab, wenn Daten fehlen, veraltet oder unplausibel sind."""
import sys,json,re,html,subprocess,pathlib,datetime as dt
from zoneinfo import ZoneInfo
H=pathlib.Path(__file__).parent; REPO=H.parent.parent; BASIS=REPO/'social/basis.json'
API='https://cleverfaktor.de/wp-json/cleverfaktor/v1/'; jetzt=dt.datetime.now(ZoneInfo('Europe/Berlin'))
def get(u):
    r=subprocess.run(['curl','-sf','-m','25','--retry','2',u],capture_output=True,text=True)
    if r.returncode or not r.stdout: sys.exit('FEHLER nicht abrufbar: '+u)
    return r.stdout
num=lambda s:float(re.sub(r'[^\d,]','',s).replace(',','.'))
de=lambda v:f'{v:,.2f}'.replace(',','X').replace('.',',').replace('X','.')
T=['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag']; KT=['MO','DI','MI','DO','FR','SA','SO']
lang=lambda d:f'{T[d.weekday()]}, {d:%d.%m.%Y}'
spanne=lambda a,b:f'{a:%d.}–{b:%d.%m.%Y}' if a.month==b.month else (f'{a:%d.%m.}–{b:%d.%m.%Y}' if a.year==b.year else f'{a:%d.%m.%Y}–{b:%d.%m.%Y}')
def tag(s):   # "18.12." -> Datum, das hoechstens ein Jahr zurueckliegt
    t,m=map(int,s.strip('.').split('.')[:2]); d=dt.date(jetzt.year,m,t)
    return d if d<=jetzt.date() else dt.date(jetzt.year-1,m,t)
A7=dict(aapl='Apple',msft='Microsoft',nvda='Nvidia',googl='Alphabet',amzn='Amazon',meta='Meta',tsla='Tesla')
KR=dict(btc=('Bitcoin','BTC'),eth=('Ethereum','ETH'),sol=('Solana','SOL'))
def lade():
    m=json.loads(get(API+'marktdaten'))['items']; w=json.loads(get(API+'news-woche'))['text']; h=get('https://cleverfaktor.de/marktueberblick/'); fg=json.loads(get(API+'feargreed')); ba=json.loads(BASIS.read_text())
    sp={}
    for r in h.split('cf-mu-row-name')[1:]:
        k=re.search(r'data-cf-md="(\w+)\.',r); q=re.search(r'<polyline[^>]*points="([^"]+)"',r)
        if k and q: sp.setdefault(k[1],q[1])
    t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',h)))
    ks=re.search(r'Krypto 24H Stand (\d\d:\d\d) Uhr',t); ak=re.search(r'Schwergewichte Vortag Stand ([\d.]+), (\d\d:\d\d) Uhr',t); ix=re.search(r'Indizes & ETFs Vortag Stand ([\d.]+),',t); bz=re.search(r'Schlusskurs vom \w+, (\d\d\.\d\d\.\d{4})',w)
    if not(ks and ak and ix and bz): sys.exit('FEHLER Stand-Angaben auf der Homepage nicht gefunden')
    schluss=tag(ak[1]); basisd=dt.datetime.strptime(bz[1],'%d.%m.%Y').date(); bd=dt.date.fromisoformat(ba['aktien_datum']); kb=dt.datetime.fromisoformat(ba['krypto_zeit'])
    f=[]
    if tag(ix[1])!=schluss: f.append(f'Indizes ({ix[1]}) und Aktien ({ak[1]}) haben verschiedene Tage')
    if (jetzt.date()-schluss).days>3: f.append(f'letzter Schlusskurs zu alt: {schluss}')
    if schluss<=basisd: f.append(f'keine neuen Kurse seit Vergleichstag {basisd}')
    if bd!=basisd: f.append(f'social/basis.json ist vom {bd}, die Homepage vergleicht mit {basisd}')
    if not 5<=(jetzt-kb).days<=8: f.append(f'Krypto-Basis passt nicht zu einer Woche: {kb}')
    wo=lambda n:float(re.search('^'+re.escape(n)+r' .*?([+-][\d,]+) % Woche',w,re.M)[1].replace(',','.'))
    Z=dict(I=[dict(name=n,sub=s,sp=sp.get(k),p1=m[k]['price_text'],chg=wo(q)) for k,n,s,q in (('sp500','S&P 500','US-Aktien','S&P 500'),('ndx','Nasdaq 100','US-Technologie','Nasdaq 100'),('msciworld','MSCI World','iShares ETF','MSCI World ETF'))]+[dict(name='Gold',sub='je Feinunze',sp=sp.get('gold'),p1=m['gold']['eur_text'],p2=m['gold']['usd_text'],chg=wo('Gold'))],
      A=sorted((dict(name=n,sub='',sp=sp.get(k),p1=m[k]['price_text'],chg=(num(m[k]['price_text'])/ba['aktien'][k]-1)*100) for k,n in A7.items()),key=lambda x:-x['chg']),
      K=[dict(name=n,sub=s,sp=sp.get(k),p1=m[k]['eur_text'],p2=m[k]['usd_text'],chg=(num(m[k]['eur_text'])/ba['krypto'][k]-1)*100) for k,(n,s) in KR.items()])
    for g,gr in (('I',15),('A',35),('K',45)):
        for x in Z[g]:
            if not x['sp'] or not re.search(r'\d',x['p1']): f.append('Daten fehlen: '+x['name'])
            if abs(x['chg'])>gr: f.append(f"unplausible Wochenveraenderung {x['name']}: {x['chg']:.1f} % (erst pruefen)")
            x['chg']=0.0 if abs(x['chg'])<.05 else x['chg']
    fs=[dict(name=n,wert=fg[k]['value'],stufe=fg[k]['rating'],stand='{}, {} Uhr'.format(*fg[k]['stand'].split(' ')),verlauf=[['Vor 1 Woche',fg[k]['week']],['Vor 1 Monat',fg[k]['month']],['Vor 1 Jahr',fg[k]['year']]]) for k,n in (('cnn','US-Aktienmarkt'),('cmc','Kryptomarkt'))]
    for x in fs:
        if (jetzt.date()-dt.datetime.strptime(x['stand'][:10],'%d.%m.%Y').date()).days>3: f.append('Fear & Greed veraltet: '+x['name'])
    neu=dict(aktien_datum=str(schluss),aktien={k:num(m[k]['price_text']) for k in A7},krypto_zeit=dt.datetime.combine(jetzt.date(),dt.time.fromisoformat(ks[1]),jetzt.tzinfo).isoformat(),krypto={k:num(m[k]['eur_text']) for k in KR})
    mo=schluss-dt.timedelta(days=schluss.weekday())
    return dict(Z=Z,fg=fs,schluss=schluss,uhr=ak[2],basis=basisd,kz=ks[1],kb=kb,woche=spanne(mo,schluss),neu=neu,eurusd=num(m['eurusd']['price_text']),fehler=f)
def rendern(skript,daten,ziel):
    p=pathlib.Path(ziel).parent/'_daten.json'; p.write_text(json.dumps(daten,ensure_ascii=False))
    r=subprocess.run([sys.executable,str(H/skript),str(p),str(ziel)],capture_output=True,text=True); p.unlink()
    if r.returncode: sys.exit(f'FEHLER {skript}: {r.stdout}{r.stderr[-600:]}')
def main():
    b=sys.argv[1]
    if b=='fakten':
        L=lade(); print('Woche',L['woche'],'| Vergleich mit',L['basis'],'| EUR/USD',L['eurusd'],'| Krypto-Stand',L['kz'])
        for g in 'IAK': print('\n'.join(f"  {x['name']}: {x['p1']} {x['chg']:+.1f} %" for x in L['Z'][g]))
        for x in L['fg']: print(' ',x['name'],x['wert'],x['stufe'],x['verlauf'],'Stand',x['stand'])
        print('FEHLER: '+'; '.join(L['fehler']) if L['fehler'] else 'DATEN OK'); sys.exit(bool(L['fehler']))
    if b=='bilanz':
        t=json.load(open(sys.argv[2])); o=pathlib.Path(sys.argv[3]); o.mkdir(parents=True,exist_ok=True); L=lade()
        if L['fehler']: sys.exit('FEHLER '+'; '.join(L['fehler']))
        W=dict(art='kurs',sub1='für die Woche',sub2=L['woche'],t1='Wochen',t2='bilanz'); fu=f"Veränderung zum Schlusskurs vom {L['basis']:%d.%m.%Y} · Linie: letzter Monat"
        S=[dict(W,datei='2',kat='Indizes, ETF & Gold',zeilen=L['Z']['I'],stand=f"Kurse vom {lang(L['schluss'])}, nach US-Börsenschluss",fuss=fu,ein=t['text_indizes']),
           dict(W,datei='3',kat='Aktien',zeilen=L['Z']['A'],stand=f"Kurse vom {lang(L['schluss'])}, {L['uhr']} Uhr",fuss=fu),
           dict(W,datei='4',kat='Kryptowährungen',zeilen=L['Z']['K'],stand=f"Kurse vom {lang(jetzt.date())}, {L['kz']} Uhr",fuss=f"Veränderung zum {L['kb']:%d.%m.%Y}, {L['kb']:%H:%M} Uhr · Linie: letzter Monat",ein=t['text_krypto'])]
        n=5; q=t.get('quartal')
        if q:
            G,R='#22e07f','#ff4d5e'; F=[]
            for c,x in zip(('#3fa9ff','#25d5d0','#a8ec3a'),q['firmen']):
                w=x.get('waehrung','$'); u=float(x['umsatz_prozent']); g=float(x['gewinn']); z=float(x['erwartet']); kurs=1 if w=='€' else (L['eurusd'] if w=='$' else sys.exit('FEHLER Waehrung '+w))
                lab=lambda k,v:k if w=='€' else f'{k} ({de(v)} {w})'
                F.append(dict(name=x['name'],tag=x['tag'],farbe=c,werte=[['Umsatz zum Vorjahr',f"{'+' if u>=0 else '−'}{abs(u):.0f} %",G if u>=0 else R],[lab('Gewinn/Aktie',g),de(g/kurs)+' €',G if g>=z else R],[lab('Erwartet',z),de(z/kurs)+' €','#ffffff']]))
            S.append(dict(art='quartal',datei='5',t1='Quartals',t2='zahlen',sub1='für die Woche',sub2=L['woche'],firmen=F,ein=q['text'])); n=6
        sz=t.get('satz') or 'Wer lag vorn, wer hinten, und wie nervös sind die Anleger? Wisch dich durch.'
        if len(sz)>95: sys.exit('FEHLER Satz auf dem Titelbild zu lang (hoechstens 95 Zeichen)')
        rendern('titelbild.py',dict(woche=L['woche'],trend=L['Z']['I'][0]['chg'],satz=sz,quartal=bool(q)),o/'1.jpg')
        rendern('vorlagen2.py',S,o)
        rendern('render.py',dict(typ='feargreed',datum=f'{jetzt:%d.%m.%Y}',titel=['Fear & ','Greed Index'],maerkte=L['fg'],einordnung=t['text_feargreed']),o/f'{n}.jpg')
        (o/'neue-basis.json').write_text(json.dumps(L['neu'],indent=1)+'\n'); print('OK',n,'Seiten, Woche',L['woche'])
    if b=='dividenden':
        mo=dt.date.fromisoformat(sys.argv[2]); fr=mo+dt.timedelta(days=4); assert mo.weekday()==0
        for a in json.load(open(REPO/'dividenden.json'))['aktien']:
            for z in a.get('zahlungen',[]):
                for art,k in (('ZAHLTAG','datum'),('EX-TAG','ex')):
                    if z.get(k) and str(mo)<=z[k]<=str(fr): print(art,z[k],a['name'],z['betrag'],a['waehrung'],z.get('status'))
    if b=='termine':
        t=json.load(open(sys.argv[2])); o=pathlib.Path(sys.argv[3]); o.mkdir(parents=True,exist_ok=True); mo=dt.date.fromisoformat(t['montag'])
        if mo.weekday() or not 0<(mo-jetzt.date()).days<=7: sys.exit('FEHLER montag muss der kommende Montag sein')
        wo=spanne(mo,mo+dt.timedelta(days=4)); B=dict(datum=wo,titel=['Börsen','termine'])
        if len(t['top'])!=4 or len(t['tage'])!=5: sys.exit('FEHLER genau 4 Haupttermine und 5 Tage noetig')
        for c,x in zip(('#3fa9ff','#25d5d0','#a8ec3a','#ffd23d'),t['top']): x['farbe']=c
        for i,x in enumerate(t['tage']):
            d=mo+dt.timedelta(days=i); x.update(tag=KT[i],datum=f'{d:%d.%m.}')
            for y in x['termine']:
                if not re.fullmatch(r'\d\d:\d\d|ganztags|ab Mo|offen',y[1]): sys.exit(f'FEHLER Uhrzeit fehlt oder falsch: {y}')
        rendern('render.py',dict(B,typ='termine1',top=t['top']),o/'1.jpg'); rendern('render.py',dict(B,typ='termine2',tage=t['tage']),o/'2.jpg'); n=2
        if t.get('dividenden'):
            teile=[]
            for ti,un,k in (('Zahltag','Das Geld kommt aufs Konto','zahltag'),('Ex-Tag','Ab hier ohne Anspruch auf die Dividende','ex')):
                z=[]
                for x in sorted(t['dividenden'].get(k,[]),key=lambda x:x['datum']):
                    d=dt.date.fromisoformat(x['datum']); assert mo<=d<=mo+dt.timedelta(days=4),x
                    w=x['waehrung']; eur=x.get('eur') or (x['betrag'] if w=='€' else x['betrag']/t['kurse'][w])
                    z.append([f'{KT[d.weekday()]} {d:%d.%m.}',x['name'],de(eur+1e-9)+' €','' if w=='€' else de(x['betrag']+1e-9)+' '+w])
                if z: teile.append([ti,un,z])
            rendern('vorlagen2.py',[dict(art='liste',datei='3',t1='Dividenden',t2='termine',sub1='für die Woche',sub2=wo,stand='Beträge je Aktie vor Steuern',fuss='Euro-Werte gerundet, nach aktuellem Wechselkurs',teile=teile)],o); n=3
        print('OK',n,'Seiten, Woche',wo)
main()
