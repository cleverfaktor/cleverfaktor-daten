#!/usr/bin/env python3
"""
CleverFaktor Wochenquiz: quiz-fragen.json und quiz-rueckblick.json prüfen.

Aufruf (im Repository-Hauptordner):  python3 tools/quiz_pruefen.py
Zeigt am Ende, wie viele Wochen der Fragenvorrat noch reicht.
Bei einem Fehler: Meldungen und Exit-Code 1.
"""
import json
import re
import sys
from datetime import date, timedelta

VERBOTEN = re.compile(r"[<>]|\*\*|\]\(|\b(wir|uns|unser|unsere|ich)\b|[a-zäöü][:*_]innen|CleverFactor", re.I)
fehler = []


def text(wo, x, laenge):
    if not isinstance(x, str) or not x.strip():
        fehler.append(f"{wo}: Text fehlt")
    elif len(x) > laenge:
        fehler.append(f"{wo}: {len(x)} statt höchstens {laenge} Zeichen")
    elif VERBOTEN.search(x):
        fehler.append(f"{wo}: unerlaubtes Wort oder Zeichen in „{x}“")


def allgemein(q, wo):
    text(wo + " k", q.get("k"), 30)
    text(wo + " f", q.get("f"), 175)
    text(wo + " e", q.get("e"), 230)
    text(wo + " t", q.get("t"), 45)
    if not re.fullmatch(r"/[a-z0-9-]+/", q.get("l", "")):
        fehler.append(f"{wo}: Link muss eine eigene Seite wie /etf/ sein")


def auswahl(q, wo):
    allgemein(q, wo)
    a = q.get("a")
    if not isinstance(a, list) or not 2 <= len(a) <= 4 or len(set(a)) != len(a):
        fehler.append(f"{wo}: 2 bis 4 verschiedene Antworten nötig")
        return
    for x in a:
        text(wo + " a", x, 95)
    if type(q.get("r")) is not int or not 0 <= q["r"] < len(a):
        fehler.append(f"{wo}: r zeigt auf keine Antwort")


def schaetz(q, wo):
    allgemein(q, wo)
    try:
        if not q["min"] < q["wert"] < q["max"] or q["schritt"] <= 0 or not q["min"] <= q["start"] <= q["max"]:
            fehler.append(f"{wo}: Werte passen nicht in den Bereich")
        if abs(q["start"] - q["wert"]) <= max(q["wert"] * 0.1, q["schritt"]):
            fehler.append(f"{wo}: Startwert liegt schon in der Lösung")
        if q["einheit"] not in ("€", "%", "Jahre", "g", "Monate", "Tage", "Stück"):
            fehler.append(f"{wo}: Einheit unbekannt")
        if "teile" in q and sum(t[1] for t in q["teile"]) != q["wert"]:
            fehler.append(f"{wo}: Teile ergeben nicht den Wert")
    except KeyError as x:
        fehler.append(f"{wo}: Feld {x} fehlt")


d = json.load(open("quiz-fragen.json", encoding="utf-8"))
start = date.fromisoformat(d["start"])
if start.weekday() != 6:
    fehler.append("start muss ein Sonntag sein")
ids, fragen = [], []
for g in ("mittel", "knifflig", "schaetz", "ueben"):
    for q in d[g]:
        (schaetz if g == "schaetz" else auswahl)(q, q.get("id", "?"))
        ids.append(q["id"])
        fragen.append(q["f"] + str(sorted(q.get("a", []))))
if len(set(ids)) != len(ids):
    fehler.append("doppelte id")
if len(set(fragen)) != len(fragen):
    fehler.append("doppelte Frage")
if len(d["ueben"]) < 5:
    fehler.append("mindestens 5 Übungsfragen nötig")

r = json.load(open("quiz-rueckblick.json", encoding="utf-8"))
for tag, q in r["runden"].items():
    if date.fromisoformat(tag).weekday() != 6:
        fehler.append(f"Rückblick {tag}: kein Sonntag")
    auswahl(q, "Rückblick " + tag)

if fehler:
    print("FEHLER:\n- " + "\n- ".join(fehler))
    sys.exit(1)
wochen = min(len(d["mittel"]) // 2, len(d["knifflig"]), len(d["schaetz"]))
heute = date.today()
rest = wochen - max(0, (heute - start).days // 7)
print(f"OK: {len(ids)} Fragen, {len(r['runden'])} Rückblick-Fragen. Vorrat bis {start + timedelta(days=7 * wochen - 1)}, noch {rest} Wochen.")
