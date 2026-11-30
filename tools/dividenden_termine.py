#!/usr/bin/env python3
"""Termine (Ex-Tag und Zahltag) fuer den Dividendenkalender von cleverfaktor.de.

Laeuft woechentlich sonntags (GitHub Action "Dividenden-Termine"). Fuer jede Aktie und jeden ETF in dividenden.json:

1. Termine der letzten zwei Jahre und angekuendigte Termine holen
   - USA: Nasdaq-Dividendenhistorie (Ex-Tag, Zahltag, Betrag, auch bereits angekuendigte Zahlungen)
   - alle: Yahoo Finance ueber yfinance (Ex-Tage aus der Historie, naechster Ex-Tag und Zahltag aus dem Kalender)
   - fehlt der Zahltag in der Quelle, wird er aus dem Ex-Tag abgeleitet: zuerst ueber den bei dieser Aktie
     beobachteten Abstand (fruehere Laeufe), sonst ueber den ueblichen Abstand im Land. Solche Zahltage
     tragen "zq": "regel".
2. "zahlungen" fuer den laufenden Monat und die naechsten 11 Monate neu aufbauen, jede Zahlung mit Tag:
   - angekuendigt laut Quelle: status "bestaetigt", Ex-Tag und Zahltag laut Quelle
   - noch nicht angekuendigt: status "geschaetzt", "q": "plan", Termin = Vorjahrestermin um ein Jahr
     verschoben (Wochenende -> naechster Werktag), Betrag = aktuelle Schaetzung
   - von Hand eingetragene Zahlungen (Quartalspruefung) gehen vor: voller Termin bleibt, nur ein Monat
     bekommt den Tag aus der Quelle bzw. dem Vorjahr; ihr Betrag und Status bleiben.
3. "termine" (Verlauf, hoechstens 30 Eintraege) und "plan_bis" (bis wann die Zahlungen vollstaendig sind)
   speichern. Das Plugin nutzt die Monatsschaetzung nur noch nach plan_bis.

Nie geaendert: Schaetzbetraege, Quellensteuer, Hinweise, ISIN, Namen. Kein Eintrag wird hinzugefuegt/entfernt.
Bei zu vielen Abruffehlern (ueber 25 %) wird nichts geschrieben.
Test ohne Netz: CF_MOCK_TERMINE=pfad.json  ({ticker: {"hist": [[ex, zahl|null, betrag]], "next": [ex, zahl]}})
"""
import json, os, sys, time, datetime as dt, urllib.request

HEUTE = dt.date.fromisoformat(os.environ['CF_HEUTE']) if os.environ.get('CF_HEUTE') else dt.date.today()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATEI = os.path.join(ROOT, 'dividenden.json')
TICKER = os.path.join(ROOT, 'tools', 'tickers.json')
BERICHT = os.path.join(ROOT, 'termine-bericht.md')
MAX_FEHLER_ANTEIL = 0.25
PAUSE = float(os.environ.get('CF_PAUSE', '0.5'))

# Ueblicher Abstand Ex-Tag -> Zahltag, wenn die Quelle keinen Zahltag nennt: ('w', Werktage) oder ('k', Kalendertage)
# Groesster plausibler Abstand Ex-Tag -> Zahltag (Tage); laengere Angaben der Quelle werden verworfen
MAX_ABSTAND = {'Japan': 110, 'Südkorea': 60, 'Taiwan': 60, 'Australien': 50, 'Großbritannien': 60, 'Irland': 60}
ABSTAND_LAND = {
    'Deutschland': ('w', 2), 'Frankreich': ('w', 2), 'Italien': ('w', 2), 'Spanien': ('w', 2), 'Schweiz': ('w', 2),
    'Schweden': ('w', 3), 'Niederlande': ('k', 21), 'Großbritannien': ('k', 28), 'Irland': ('k', 28),
    'USA': ('k', 14), 'Kanada': ('k', 15), 'Australien': ('k', 28), 'Japan': ('k', 75), 'Singapur': ('k', 14),
    'Hongkong': ('k', 21), 'Südkorea': ('k', 30), 'Taiwan': ('k', 30),
    'Irland (Fondsdomizil)': ('k', 14), 'Deutschland (Fondsdomizil)': ('w', 2),
}
# Toleranz (Tage) beim Zuordnen zweier Zahlungen derselben Periode
TOL = {'monatlich': 40, 'quartalsweise': 40, 'halbjährlich': 75, 'halbjaehrlich': 75, 'jährlich': 150, 'jaehrlich': 150}
PRO_JAHR = {'monatlich': 12, 'quartalsweise': 4, 'halbjährlich': 2, 'halbjaehrlich': 2, 'jährlich': 1, 'jaehrlich': 1}


def werktag_vor(d):
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def plus_werktage(d, n):
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def ein_jahr_spaeter(d, ex=False):
    """Gleicher Kalendertag ein Jahr spaeter. Faellt er aufs Wochenende: Zahltag -> naechster Werktag,
    Ex-Tag -> vorheriger Werktag (Ex-Tage liegen meist am Monatsende bzw. vor dem Stichtag)."""
    try:
        x = d.replace(year=d.year + 1)
    except ValueError:  # 29.02.
        x = d.replace(year=d.year + 1, day=28)
    if ex:
        return werktag_zurueck(x)
    y = werktag_vor(x)
    return y if y.month == x.month else werktag_zurueck(x)   # Monatsende: nicht in den Folgemonat rutschen


def werktag_zurueck(d):
    while d.weekday() >= 5:
        d -= dt.timedelta(days=1)
    return d


def iso(d):
    return d.isoformat() if d else None


def dat(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except Exception:
        return None


# ---------- Quellen ----------

def nasdaq(sym):
    """[(ex, zahl|None, betrag)] laut Nasdaq, nur US-Werte. Enthaelt auch angekuendigte Zahlungen."""
    url = 'https://api.nasdaq.com/api/quote/%s/dividends?assetclass=stocks' % sym.replace('-', '.')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36', 'Accept': 'application/json, text/plain, */*', 'Accept-Language': 'en-US,en;q=0.9', 'Origin': 'https://www.nasdaq.com', 'Referer': 'https://www.nasdaq.com/'})
    raw = urllib.request.urlopen(req, timeout=20).read()
    j = json.loads(raw)
    if os.environ.get('CF_DEBUG') and sym in ('KO', 'AAPL', 'MAIN'):
        print('NASDAQ', sym, raw[:600])
    rows = (((j or {}).get('data') or {}).get('dividends') or {}).get('rows') or []
    out = []
    for r in rows:
        def p(s):
            try:
                return dt.datetime.strptime(s, '%m/%d/%Y').date()
            except Exception:
                return None
        ex, za = p(r.get('exOrEffDate', '')), p(r.get('paymentDate', ''))
        try:
            b = float(str(r.get('amount', '')).replace('$', '').replace(',', ''))
        except Exception:
            b = None
        if ex and ex >= HEUTE - dt.timedelta(days=760):
            out.append((ex, za, b))
    return sorted(out)


SA_BOERSE = {'DE': 'etr', 'PA': 'epa', 'AS': 'ams', 'MI': 'bit', 'MC': 'bme', 'SW': 'swx', 'L': 'lon', 'TO': 'tsx',
             'AX': 'asx', 'T': 'tyo', 'HK': 'hkg', 'SI': 'sgx', 'ST': 'sto', 'KS': 'krx', 'TW': 'tpe', 'BR': 'ebr',
             'CO': 'cph', 'OL': 'osl', 'HE': 'hel', 'VI': 'vie', 'LS': 'els'}


def stockanalysis(sym):
    """[(ex, zahl|None, betrag|None)] laut stockanalysis.com (Ex-Tag, Stichtag, Zahltag je Zahlung, alle Boersen)."""
    import re, html
    if '.' in sym:
        base, suf = sym.rsplit('.', 1)
        b = SA_BOERSE.get(suf)
        if not b:
            return []
        url = 'https://stockanalysis.com/quote/%s/%s/dividend/' % (b, base.replace('-', '.'))
    else:
        url = 'https://stockanalysis.com/stocks/%s/dividend/' % sym.lower().replace('-', '.')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36', 'Accept': 'text/html', 'Accept-Language': 'en-US,en;q=0.9'})
    t = urllib.request.urlopen(req, timeout=25).read().decode('utf-8', 'replace')
    i = t.find('Dividend History')
    tab = t[i:] if i > -1 else t
    out = []
    MO = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)'
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', tab, re.S)[:40]:
        cells = [html.unescape(re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)]
        if len(cells) < 4:
            continue
        def p(x):
            m = re.match(MO + r' \d{1,2}, \d{4}$', x)
            return dt.datetime.strptime(x, '%b %d, %Y').date() if m else None
        ex, za = p(cells[0]), p(cells[3])
        m = re.search(r'([0-9]+(?:\.[0-9]+)?)', cells[1].replace(',', ''))
        b = float(m.group(1)) if m else None
        if ex and ex >= HEUTE - dt.timedelta(days=760):
            out.append((ex, za, b))
    if os.environ.get('CF_DEBUG') and sym in ('KO', 'ALV.DE', 'NESN.SW', 'MAIN', '7203.T', 'ULVR.L'):
        print('SA', sym, url, len(t), out[:4])
    return sorted(out)


def yahoo(ticker):
    """([(ex, None, betrag)], naechster (ex, zahl) oder None) laut Yahoo."""
    import yfinance as yf
    t = yf.Ticker(ticker)
    hist = []
    s = t.dividends
    if s is not None:
        for idx, val in s.items():
            d = idx.date() if hasattr(idx, 'date') else idx
            if d >= HEUTE - dt.timedelta(days=760):
                hist.append((d, None, float(val)))
    nxt = None
    try:
        c = t.calendar or {}
        ex, za = c.get('Ex-Dividend Date'), c.get('Dividend Date')
        ex = ex if isinstance(ex, dt.date) else None
        za = za if isinstance(za, dt.date) else None
        if ex:
            nxt = (ex, za if (za and za >= ex and (za - ex).days < 120) else None)
    except Exception:
        pass
    return sorted(hist), nxt


def yahoo_suche(isin):
    import yfinance as yf
    try:
        q = yf.Search(isin, max_results=8).quotes or []
    except Exception:
        return None
    syms = [x.get('symbol') for x in q if x.get('symbol')]
    for end in ('.DE', '.AS', '.L', '.PA', '.MI', '.SW'):
        for s in syms:
            if s.endswith(end):
                return s
    return syms[0] if syms else None


def mock(ticker):
    m = json.load(open(os.environ['CF_MOCK_TERMINE']))
    if ticker not in m:
        raise RuntimeError('kein Mock')
    e = m[ticker]
    hist = [(dat(a), dat(b) if b else None, c) for a, b, c in e.get('hist', [])]
    nx = e.get('next')
    return sorted(hist), ((dat(nx[0]), dat(nx[1]) if nx[1] else None) if nx else None)


# ---------- Aufbau ----------

def abstand(a, termine):
    """Abstand Ex -> Zahltag fuer diese Aktie: Median der bekannten Paare aus der Quelle, sonst Landesregel."""
    paare = sorted((t['zahl_d'] - t['ex_d']).days for t in termine if t.get('zahl_d') and t.get('zq') != 'regel')
    if paare:
        return ('k', paare[len(paare) // 2])
    return ABSTAND_LAND.get(a.get('land', ''), ('k', 14))


def zahltag_aus(ex, ab):
    return plus_werktage(ex, ab[1]) if ab[0] == 'w' else werktag_vor(ex + dt.timedelta(days=ab[1]))


BOERSE_WAEHRUNG = {'DE': 'EUR', 'PA': 'EUR', 'AS': 'EUR', 'MI': 'EUR', 'MC': 'EUR', 'SW': 'CHF', 'T': 'JPY', 'AX': 'AUD', 'TO': 'CAD', 'ST': 'SEK', 'HK': 'HKD', 'SI': 'SGD'}
SYM = {}


def sym_suffix(a):
    s = SYM.get(a.get('id'), '') or ''
    return s.rsplit('.', 1)[1] if '.' in s else ''


def gleiche_periode(a, b, rhythmus):
    return abs((a - b).days) < TOL.get(rhythmus, 40) / 2


def regulaer(termine, rhythmus):
    """Sonderzahlungen aussortieren: je Periode nur die Zahlung, deren Betrag am naechsten am ueblichen liegt."""
    if not PRO_JAHR.get(rhythmus) or not termine:
        return termine
    bt = sorted(t['betrag'] for t in termine if t.get('betrag'))
    med = bt[len(bt) // 2] if bt else None
    out = []
    for t in termine:
        nah = [o for o in out if gleiche_periode(o['zahl_d'], t['zahl_d'], rhythmus)]
        if not nah:
            out.append(t)
            continue
        o = nah[0]
        if med and t.get('betrag') and o.get('betrag') and abs(t['betrag'] - med) < abs(o['betrag'] - med):
            out[out.index(o)] = t
    return out


def baue(a, quell, nxt, alt_termine):
    """Gibt (zahlungen, termine, plan_bis, hinweise) zurueck."""
    hinweise = []
    # Verlauf zusammenfuehren: Quelle + fruehere Laeufe (dort koennen Zahltage aus dem Yahoo-Kalender stehen)
    tm = {}
    for t in alt_termine or []:
        ex = dat(t.get('ex'))
        if ex:
            tm[ex] = {'ex_d': ex, 'zahl_d': None if t.get('zq') == 'regel' else dat(t.get('zahl')), 'betrag': t.get('betrag')}
    mx = MAX_ABSTAND.get(a.get('land', ''), 45)

    def plausibel(ex, za):
        return za and 0 <= (za - ex).days <= mx
    for ex, za, b in quell:
        e = tm.get(ex) or {'ex_d': ex}
        if plausibel(ex, za):
            e['zahl_d'], e['zq'] = za, None
        if b is not None:
            e['betrag'] = round(b, 6)
        tm[ex] = e
    if nxt and nxt[0]:
        e = tm.get(nxt[0]) or {'ex_d': nxt[0], 'betrag': None}
        if plausibel(nxt[0], nxt[1]):
            e['zahl_d'], e['zq'] = nxt[1], None
        tm[nxt[0]] = e
    termine = sorted(tm.values(), key=lambda t: t['ex_d'])
    termine = [t for t in termine if t['ex_d'] >= HEUTE - dt.timedelta(days=760)]
    ab = abstand(a, termine)
    for t in termine:
        if not t.get('zahl_d'):
            t['zahl_d'], t['zq'] = zahltag_aus(t['ex_d'], ab), 'regel'

    start = HEUTE.replace(day=1)
    ende = dt.date(start.year + 1, start.month, 1)  # exklusiv: laufender Monat + 11 Folgemonate
    rh = a.get('rhythmus', '')
    tol = TOL.get(rh, 40)
    nach = a.get('schaetzung_nach_monat') or {}

    def schaetz(d):
        return nach.get(str(d.month)) or a.get('schaetzung_betrag')

    # 1) Zahlungen laut Quelle im Zeitraum (gezahlt im laufenden Monat oder angekuendigt)
    ist = [t for t in termine if start <= t['zahl_d'] < ende]
    ist_reg = regulaer(ist, rh)
    # Betraege der Quelle nur, wenn die Handelswaehrung sicher der Waehrung des Eintrags entspricht; sonst die gepflegte Schaetzung
    quell_betrag = (a.get('land') == 'USA' and a.get('waehrung') == 'USD') or (sym_suffix(a) in BOERSE_WAEHRUNG and BOERSE_WAEHRUNG[sym_suffix(a)] == a.get('waehrung'))
    zahl = []
    for t in ist:
        sonder = t not in ist_reg
        b = t.get('betrag') if (quell_betrag and t.get('betrag')) else (None if sonder else schaetz(t['zahl_d']))
        if b is None:
            continue
        zahl.append({'datum': iso(t['zahl_d']), 'ex': iso(t['ex_d']), 'betrag': b, 'status': 'bestaetigt', 'q': 'quelle',
                     **({'zq': 'regel'} if t.get('zq') == 'regel' else {}), **({'sonder': True} if sonder else {})})
    # 2) Noch nicht angekuendigte Zahlungen aus den LETZTEN Zahlungen fortschreiben (Peters Vorgabe 30.11.2026):
    #    Rhythmus aus den Abstaenden der juengsten regulaeren Zahlungen (monatlich/quartalsweise/halbjaehrlich/jaehrlich),
    #    ab der letzten bekannten Zahlung im Rhythmus weiter. Tag: Zahltag desselben Monats im Vorjahr, wenn es ihn
    #    im gleichen Rhythmus gab, sonst der Tag im Monat der letzten Zahlung (am Monatsende der letzte Werktag).
    #    So wechselt z. B. SL Green (bis 12/2025 monatlich, seit 2026 quartalsweise) automatisch richtig.
    import calendar
    bek = sorted([t for t in termine if t['zahl_d'] < ende], key=lambda t: t['zahl_d'])
    # regulaere Zahlungen: Mini-Zahlungen (unter 25 % des ueblichen Betrags) raus, je Periode (< 20 Tage) eine Zahlung
    bt = sorted(t['betrag'] for t in bek[-8:] if t.get('betrag'))
    med = bt[len(bt) // 2] if bt else None
    reg = []
    for i, t in enumerate(bek):
        # Mini-Zusatzzahlung (z. B. Iberdrola 0,005 EUR): unter 25 % des ueblichen Betrags UND binnen 60 Tagen eine weitere Zahlung
        nah = [o for o in bek if o is not t and abs((o['zahl_d'] - t['zahl_d']).days) < 60]
        if med and t.get('betrag') is not None and t['betrag'] < 0.25 * med and nah:
            continue
        if reg and (t['zahl_d'] - reg[-1]['zahl_d']).days < 20:
            o = reg[-1]
            if med and t.get('betrag') and o.get('betrag') and abs(t['betrag'] - med) < abs(o['betrag'] - med):
                reg[-1] = t
            continue
        reg.append(t)
    if reg:
        letzte = reg[-1]
        L = letzte['zahl_d']
        jahr = [t for t in reg if L - dt.timedelta(days=350) < t['zahl_d'] <= L]
        vorjahr = [t for t in reg if L - dt.timedelta(days=715) < t['zahl_d'] <= L - dt.timedelta(days=350)]
        gaps = [(reg[i]['zahl_d'] - reg[i - 1]['zahl_d']).days for i in range(max(1, len(reg) - 2), len(reg))]
        g = sorted(gaps)[len(gaps) // 2] if gaps else (365 // max(1, PRO_JAHR.get(rh, 1)))
        schritt = 1 if g < 45 else 3 if g < 135 else 6 if g < 270 else 12
        n = 12 // schritt
        # Rhythmuswechsel (z. B. SL Green: bis 12/2025 monatlich, seit 2026 quartalsweise; UDR umgekehrt):
        # Anzahl Zahlungen im letzten Jahr weicht deutlich vom Jahr davor ab -> nur das neue Muster verwenden
        wechsel = bool(vorjahr) and abs(len(jahr) - len(vorjahr)) >= max(2, len(vorjahr) // 3)
        if wechsel:
            soll = schritt * 30.44
            w = [letzte]
            for t in reversed(reg[:-1]):
                r = (w[0]['zahl_d'] - t['zahl_d']).days / soll
                if not (0.6 <= r <= 1.6):
                    break
                # gehoert t selbst noch zum alten Muster (enger/weiter Abstand zu seinem Vorgaenger)?
                i = reg.index(t)
                if i > 0:
                    r0 = (t['zahl_d'] - reg[i - 1]['zahl_d']).days / soll
                    if not (0.6 <= r0 <= 1.6) and len(w) >= 2:
                        break
                w.insert(0, t)
            jahr = w
        # mehr Zahlungen als ueblich (Sonder-/Kapitalrueckzahlungen): untypischste Betraege weglassen
        soll_n = max(n, len(vorjahr)) if not wechsel else n
        while len(jahr) > soll_n:
            mj = sorted(t.get('betrag') or 0 for t in jahr)[len(jahr) // 2]
            jahr.remove(max(jahr, key=lambda t: abs((t.get('betrag') or mj) - mj)))
        bj = [t['betrag'] for t in jahr if t.get('betrag')]
        schwankend = schritt >= 6 or (len(bj) > 1 and max(bj) > 1.2 * min(bj))
        lag = max(0, (letzte['zahl_d'] - letzte['ex_d']).days)
        tag = L.day
        monatsende = tag >= calendar.monthrange(L.year, L.month)[1] - 3
        # Toleranz: halber kleinster Abstand zwischen den Zahlungen des Musters (unregelmaessige Termine wie Juni/September)
        ab_j = [(jahr[i]['zahl_d'] - jahr[i - 1]['zahl_d']).days for i in range(1, len(jahr))]
        tol_tage = max(10, (min(ab_j) if ab_j else schritt * 30.44) / 2)

        def eintragen(za, ex, zq, vb):
            if not (start <= za < ende):
                return
            if any(not z.get('sonder') and abs((dat(z['datum']) - za).days) < tol_tage for z in zahl):
                return
            if za < HEUTE - dt.timedelta(days=3):
                hinweise.append('erwartete Zahlung um den %s fehlt in der Quelle' % za.strftime('%d.%m.%Y'))
            if quell_betrag and letzte.get('betrag'):
                # schwankende Betraege (Zwischen-/Schlussdividende, ETF-Quartale): Betrag desselben Zeitpunkts im Vorjahr
                b = vb if (vb and schwankend) else letzte['betrag']
            else:
                b = schaetz(za)
            zahl.append({'datum': iso(za), 'ex': iso(ex), 'betrag': b, 'status': 'geschaetzt', 'q': 'plan', **({'zq': 'regel'} if zq == 'regel' else {})})

        # a) Zahlungen des letzten Jahres mit ihren echten Terminen ein (bzw. zwei) Jahre weiter
        for t in jahr:
            za, ex = t['zahl_d'], t['ex_d']
            for _ in range(2):
                za, ex = ein_jahr_spaeter(za), ein_jahr_spaeter(ex, True)
                eintragen(za, ex, t.get('zq'), t.get('betrag'))
        # b) nach einem Rhythmuswechsel bzw. bei zu wenig Verlauf: Luecken im Rhythmus ab der letzten Zahlung fuellen
        if wechsel or len(jahr) < n:
            y, m = L.year, L.month
            while True:
                m += schritt
                y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
                m0 = dt.date(y, m, 1)
                if m0 >= ende:
                    break
                lt = calendar.monthrange(y, m)[1]
                za = m0.replace(day=lt if monatsende else min(tag, lt))
                za = werktag_zurueck(za) if monatsende or werktag_vor(za).month != m else werktag_vor(za)
                eintragen(za, werktag_zurueck(za - dt.timedelta(days=lag)), letzte.get('zq'), None)
        zahl.sort(key=lambda z: z['datum'])
    bek = reg

    # 3) von Hand eingetragene Zahlungen (Quartalspruefung) gehen vor
    for h in a.get('zahlungen', []):
        if h.get('q') in ('plan', 'quelle'):
            continue  # selbst erzeugt (frueherer Lauf), wird neu berechnet
        hd = h.get('datum', '')
        if len(hd) == 10:
            d = dat(hd)
            if not d or not (start <= d < ende):
                continue
            treffer = [z for z in zahl if not z.get('sonder') and abs((dat(z['datum']) - d).days) < tol / 2]
            for z in treffer:
                zahl.remove(z)
            e = dict(h)
            if not e.get('ex') and treffer and treffer[0].get('ex'):
                e['ex'] = treffer[0]['ex']
            e['hand'] = True
            zahl.append(e)
        elif len(hd) == 7:
            treffer = [z for z in zahl if z['datum'][:7] == hd and not z.get('sonder')]
            if treffer:
                z = treffer[0]
                # wird zur Hand-Zahlung mit Tag (bleibt bei kuenftigen Laeufen so stehen)
                if z.get('q') == 'plan':
                    z['zq'] = 'regel'   # Tag nur aus dem Vorjahr abgeleitet
                z.pop('q', None)
                z['betrag'] = h.get('betrag', z['betrag'])
                z['status'] = h.get('status', z['status'])
                z['hand'] = True
            else:
                e = dict(h)
                e['hand'] = True
                zahl.append(e)
                hinweise.append('Zahlung %s ohne Tag (keine Quelle, kein Vorjahrestermin)' % hd)
    for z in zahl:
        if z.pop('sonder', None):
            z['sub'] = 'Sonderdividende'
    zahl.sort(key=lambda z: z['datum'])
    plan_bis = iso(ende - dt.timedelta(days=1)) if bek or ist else None
    verlauf = [{'ex': iso(t['ex_d']), 'zahl': iso(t['zahl_d']), **({'betrag': t['betrag']} if t.get('betrag') is not None else {}), **({'zq': 'regel'} if t.get('zq') == 'regel' else {})} for t in termine][-30:]
    return zahl, verlauf, plan_bis, sorted(set(hinweise))


def main():
    d = json.load(open(DATEI, encoding='utf-8'))
    T = json.load(open(TICKER, encoding='utf-8'))
    vorher = json.dumps(d, ensure_ascii=False, sort_keys=True)
    n, fehler, ohne, bericht, t_neu = 0, [], [], [], False
    zaehl = {'sa': 0, 'sa_fehler': 0, 'nasdaq': 0}
    for a in d['aktien']:
        if a.get('rhythmus') in ('keine Schätzung', 'unregelmäßig'):
            continue
        cfg = T.setdefault(a['id'], {})
        sym = cfg.get('tt') or cfg.get('t')
        n += 1
        quell, nxt = [], None
        try:
            if os.environ.get('CF_MOCK_TERMINE'):
                quell, nxt = mock(sym or a['id'])
            else:
                if not sym and a.get('isin'):
                    sym = yahoo_suche(a['isin'])
                    if sym:
                        cfg['tt'] = sym
                        t_neu = True
                if not sym:
                    raise RuntimeError('kein Ticker')
                us = '.' not in sym and a.get('land') == 'USA'
                try:
                    quell = stockanalysis(sym)
                except Exception as e:
                    quell = []
                    zaehl['sa_fehler'] += 1
                if quell:
                    zaehl['sa'] += 1
                if not quell and us:
                    try:
                        quell = nasdaq(sym)
                        if quell:
                            zaehl['nasdaq'] += 1
                    except Exception as e:
                        pass
                if not quell:
                    hist, nxt = yahoo(sym)
                    quell = hist
                else:
                    try:
                        _, nxt = yahoo(sym)
                    except Exception:
                        nxt = None
                time.sleep(PAUSE)
        except Exception as e:
            fehler.append(a['name'])
            continue
        SYM[a['id']] = sym or ''
        if not quell and not nxt:
            ohne.append(a['name'])
            continue
        f = cfg.get('f', 1.0)
        if f != 1.0:
            quell = [(ex, za, (b * f if b is not None else None)) for ex, za, b in quell]
        try:
            zahl, verlauf, plan_bis, hinw = baue(a, quell, nxt, a.get('termine'))
        except Exception as e:
            fehler.append(a['name'])
            bericht.append('- %s: Fehler beim Aufbau (%s: %s), Eintrag unveraendert' % (a['name'], type(e).__name__, e))
            continue
        a['zahlungen'] = zahl
        a['termine'] = verlauf
        if plan_bis:
            a['plan_bis'] = plan_bis
        a['termine_stand'] = HEUTE.isoformat()
        for h in hinw:
            bericht.append('- %s: %s' % (a['name'], h))
    if n and len(fehler) / n > MAX_FEHLER_ANTEIL:
        print('Abbruch: %d von %d nicht abrufbar - nichts geschrieben' % (len(fehler), n))
        return 1
    neu = json.dumps(d, ensure_ascii=False, sort_keys=True)
    if neu != vorher:
        d['updated'] = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).replace(microsecond=0).isoformat()
        json.dump(d, open(DATEI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if t_neu:
        json.dump(T, open(TICKER, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    mit = sum(1 for a in d['aktien'] if a.get('termine_stand') == HEUTE.isoformat())
    z_all = [z for a in d['aktien'] for z in a['zahlungen']]
    z_tag = sum(1 for z in z_all if len(z.get('datum', '')) == 10)
    z_ex = sum(1 for z in z_all if z.get('ex'))
    z_regel = sum(1 for z in z_all if z.get('zq') == 'regel')
    z_best = sum(1 for z in z_all if z.get('status') == 'bestaetigt')
    kopf = ['# Dividenden-Termine %s' % HEUTE.strftime('%d.%m.%Y'), '',
            'Quellen: Zahltag-Historie fuer %d Werte (stockanalysis), %d (Nasdaq), sonst Yahoo; Abruffehler stockanalysis: %d.' % (zaehl['sa'], zaehl['nasdaq'], zaehl['sa_fehler']), '',
            'Termine aktualisiert: %d von %d Werten. Zahlungen im Zeitraum: %d, davon mit Zahltag %d, mit Ex-Tag %d, angekuendigt %d, Zahltag aus Ex-Tag abgeleitet %d.' % (mit, n, len(z_all), z_tag, z_ex, z_best, z_regel), '']
    if fehler:
        kopf += ['## Nicht abrufbar (%d)' % len(fehler), ''] + ['- ' + x for x in fehler] + ['']
    if ohne:
        kopf += ['## Keine Termine bei der Quelle (%d)' % len(ohne), ''] + ['- ' + x for x in ohne] + ['']
    if bericht:
        kopf += ['## Hinweise (%d)' % len(bericht), ''] + bericht + ['']
    open(BERICHT, 'w', encoding='utf-8').write('\n'.join(kopf))
    print(kopf[2]); print(kopf[4])
    return 0


if __name__ == '__main__':
    sys.exit(main())
