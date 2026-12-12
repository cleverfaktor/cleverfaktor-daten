#!/usr/bin/env python3
"""
CleverFaktor News: neue Datei prüfen und news/index.json aktualisieren.

Aufruf (im Repository-Hauptordner):
    python3 tools/news_pruefen.py news/2026-12-15-markt-kompakt.json

- prüft die Datei gegen das Format aus der README (Abschnitt news/)
- trägt sie oben in news/index.json ein (neueste zuerst)
- hält höchstens 30 Einträge und löscht ältere Dateien aus news/
Bei einem Fehler: Meldung und Exit-Code 1, index.json bleibt unverändert.
"""

import json
import os
import re
import sys
from datetime import date, datetime

MAX_DATEIEN = 30
TYPEN = ("markt-kompakt", "wochenrueckblick")
VERBOTEN = re.compile(r"<[a-zA-Z/!]|\*\*|\]\(|\b(wir|uns|unser|unsere|ich)\b", re.IGNORECASE)


def fehler(msg):
    print("FEHLER:", msg)
    sys.exit(1)


def ist_datum(s):
    try:
        date.fromisoformat(s)
        return isinstance(s, str) and len(s) == 10
    except Exception:
        return False


def text(feld, wert, max_len, pflicht=True):
    if not isinstance(wert, str) or (pflicht and not wert.strip()):
        fehler(f"{feld} fehlt oder ist kein Text")
    if len(wert) > max_len:
        fehler(f"{feld} ist zu lang ({len(wert)} > {max_len})")
    if VERBOTEN.search(wert):
        fehler(f"{feld} enthält HTML/Markdown oder „wir/uns/ich“: {wert[:80]}")


def pruefen(pfad):
    name = os.path.basename(pfad)
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})-(markt-kompakt|wochenrueckblick)\.json", name)
    if not m:
        fehler("Dateiname muss JJJJ-MM-TT-markt-kompakt.json oder JJJJ-MM-TT-wochenrueckblick.json sein")

    with open(pfad, encoding="utf-8") as f:
        d = json.load(f)

    if d.get("id") != name[:-5]:
        fehler("id passt nicht zum Dateinamen")
    if d.get("typ") not in TYPEN or d.get("typ") != m.group(2):
        fehler("typ ungültig oder passt nicht zum Dateinamen")
    try:
        datetime.fromisoformat(d.get("erstellt", ""))
    except Exception:
        fehler("erstellt muss ISO 8601 sein, z. B. 2026-12-15T02:50:00+01:00")
    if "+" not in d["erstellt"] and not d["erstellt"].endswith("Z"):
        fehler("erstellt braucht eine Zeitzone")
    if not (ist_datum(d.get("bezug_von", "")) and ist_datum(d.get("bezug_bis", ""))):
        fehler("bezug_von/bezug_bis fehlen")
    if d["bezug_von"] > d["bezug_bis"] or d["bezug_bis"] >= m.group(1):
        fehler("Bezugszeitraum muss vor dem Erstellungstag liegen")
    if d["typ"] == "markt-kompakt" and d["bezug_von"] != d["bezug_bis"]:
        fehler("markt-kompakt: bezug_von und bezug_bis müssen gleich sein")
    if d["typ"] == "wochenrueckblick" and date.fromisoformat(d["bezug_von"]).weekday() != 0:
        fehler("wochenrueckblick: bezug_von muss ein Montag sein")

    text("titel", d.get("titel"), 110)
    text("lead", d.get("lead"), 400)
    text("beschreibung", d.get("beschreibung"), 160)

    themen = d.get("themen")
    min_t, max_t = (4, 4) if d["typ"] == "markt-kompakt" else (4, 5)
    if not isinstance(themen, list) or not (min_t <= len(themen) <= max_t):
        fehler(f"themen: {min_t}–{max_t} Einträge erwartet")
    for i, t in enumerate(themen, 1):
        text(f"themen[{i}].titel", t.get("titel"), 110)
        abs_ = t.get("absaetze")
        if not isinstance(abs_, list) or not (1 <= len(abs_) <= 4):
            fehler(f"themen[{i}].absaetze: 1–4 Absätze erwartet")
        for j, a in enumerate(abs_, 1):
            text(f"themen[{i}].absaetze[{j}]", a, 900)

    ein = d.get("eingeordnet")
    if not isinstance(ein, list) or not (1 <= len(ein) <= 3):
        fehler("eingeordnet: 1–3 Absätze erwartet")
    for j, a in enumerate(ein, 1):
        text(f"eingeordnet[{j}]", a, 900)

    aus = d.get("ausblick", [])
    if not isinstance(aus, list) or len(aus) > 8:
        fehler("ausblick: höchstens 8 Einträge")
    for a in aus:
        if not ist_datum(a.get("datum", "")):
            fehler("ausblick: datum ungültig")
        if a["datum"] < m.group(1):
            fehler(f"ausblick: Termin {a['datum']} liegt in der Vergangenheit")
        text("ausblick.text", a.get("text"), 200)

    q = d.get("quellen")
    if not isinstance(q, list) or not (1 <= len(q) <= 12):
        fehler("quellen: 1–12 Einträge erwartet")
    for e in q:
        text("quellen.name", e.get("name"), 60)
        if not str(e.get("url", "")).startswith("https://"):
            fehler("quellen.url muss mit https:// beginnen")

    return name


def index_aktualisieren(name):
    pfad = os.path.join("news", "index.json")
    with open(pfad, encoding="utf-8") as f:
        idx = json.load(f)
    dateien = [x for x in idx.get("dateien", []) if x != name]
    dateien.insert(0, name)
    dateien = sorted(set(dateien), reverse=True)
    behalten, weg = dateien[:MAX_DATEIEN], dateien[MAX_DATEIEN:]
    for alt in weg:
        p = os.path.join("news", alt)
        if os.path.exists(p):
            os.remove(p)
            print("gelöscht:", alt)
    idx = {"version": 1, "dateien": behalten}
    with open(pfad, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"OK: {name} eingetragen, index.json hat {len(behalten)} Einträge")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        fehler("Aufruf: python3 tools/news_pruefen.py news/<datei>.json")
    index_aktualisieren(pruefen(sys.argv[1]))
