# cleverfaktor-daten

Marktdaten für cleverfaktor.de

## wochenkalender.json

Wird sonntags (neue Woche), donnerstags und freitags automatisch aktualisiert und vom
Marktüberblick auf https://cleverfaktor.de/marktueberblick/ sowie der Startseiten-Kachel
„Börsentermine“ abgerufen.

- `week_start` / `week_end`: angezeigte Börsenwoche (Montag bis Freitag).
  Montag bis Freitag die laufende Woche, am Wochenende die kommende.
- `rates`: aktuelle Leitzinsen (EZB-Einlagensatz, Fed-Zielspanne, Bank-of-Japan-Leitzins).
- `events`: wichtige Termine, höchstens 5 pro Tag. `time` in deutscher Ortszeit (leer = ohne Uhrzeit).
  `type`: `notenbank`, `inflation`, `konjunktur`, `arbeitsmarkt`, `politik`,
  `unternehmen` (große Ereignisse bekannter Konzerne), `boerse` (Verfallstage,
  Indexänderungen, Börsenfeiertage), `krypto` (SEC-Fristen, Netzwerk-Upgrades, Krypto-Gesetze).
  Andere Werte zeigt die Website als „Konjunktur“ an.
  `region`: `US`, `EU`, `DE`, `JP`, `UK`, `CN` oder leer.
- `earnings`: Quartalszahlen bekannter Unternehmen, nur Datum.

Nur bestätigte Termine aus offiziellen oder etablierten Quellen. Im Zweifel weglassen.
Keine Anlageberatung.

## dividenden.json

Daten des Dividendenkalenders CleverDividende (https://cleverfaktor.de/dividendenkalender/).

- **Termine, wöchentlich sonntags** (GitHub Action „Dividenden-Termine“, nach dem Betrags-Abgleich, `.github/workflows/dividenden-termine.yml`,
  `tools/dividenden_termine.py`): baut für jeden Wert die Zahlungen des laufenden Monats und der nächsten 11 Monate
  mit **Ex-Tag und Zahltag** neu auf. Quelle für die Zahltag-Historie und angekündigte Termine: stockanalysis.com
  (alle Börsen), Reserve Nasdaq (nur Nasdaq-Werte) und Yahoo Finance. Noch nicht angekündigte Zahlungen bekommen
  die Termine des Vorjahres (Wochenende → nächster Werktag, ohne in den Folgemonat zu rutschen; Monatszahler nach
  dem jüngsten Muster). Bericht: `termine-bericht.md`.
- **Beträge, wöchentlich** (GitHub Action „Dividenden-Abgleich“, sonntags, `tools/dividenden_abgleich.py`, Ticker in
  `tools/tickers.json`): gleicht die Schätzbeträge ab und schreibt Auffälligkeiten nach `auffaelligkeiten.md`
  (und in ein GitHub-Ticket mit dem Label `dividenden-pruefung`).
- Felder je Wert: id, name, isin, waehrung, land, qst, rhythmus, zahlungen, schaetzung_monate, schaetzung_betrag,
  optional schaetzung_nach_monat, zusatz_monate, zusatz_betrag, aenderung, quelle, abgerufen,
  `termine` (Verlauf Ex-Tag/Zahltag, höchstens 30), `termine_stand`, `plan_bis` (bis dahin sind die Zahlungen
  vollständig; danach nutzt das Plugin die Monatsschätzung).
- Zahlung: `datum` (Zahltag JJJJ-MM-TT), `ex` (Ex-Tag), `betrag`, `status` (`bestaetigt` = angekündigt,
  `geschaetzt` = erwartet), `q` (`quelle` = laut Quelle, `plan` = Vorjahrestermin; ohne `q` = von Hand gepflegt),
  optional `zq: "regel"` (Zahltag aus dem Ex-Tag abgeleitet), `sub` (z. B. „Sonderdividende“), `hand`.
- **Von Hand gepflegte Zahlungen** (Quartalsprüfung) ohne `q` gehen immer vor und bleiben stehen. Einträge mit
  `q` werden bei jedem Lauf neu berechnet – nicht von Hand ändern.
- `aenderung` (Kachel „Dividendenänderungen“ in CleverDividende): `art` (`erhoehung` | `kuerzung` | `wiederaufnahme`),
  `datum` (JJJJ-MM, Monat der Ankündigung), `text` (ein sachlicher Satz), seit 24.12.2026 zusätzlich `alt` und `neu`
  (Betrag je Zahlung in der Währung des Eintrags; bei Jahresvergleichen wie SL Green der Jahresbetrag, Wiederaufnahme
  `alt: 0`) und optional `n` (Zahlungen pro Jahr zum neuen Betrag; damit rechnet das Plugin „Für dich: … € im Jahr“,
  ohne `n` „je Zahlung“). Ohne `alt`/`neu` (z. B. überholte Kürzung) zeigt das Plugin keinen Euro-Betrag.
- Die `id` eines Werts nie ändern (Besucher verlieren sonst ihren Eintrag).

### Quellensteuer-Tabelle (`quellensteuer`, seit 04.12.2026)
- `quellensteuer`: Liste je Land mit `land`, `satz` (endgültig verbleibender Satz in %, mit dem CleverDividende bei „nach Quellensteuer“ rechnet), optional `einbehalt` (was zunächst einbehalten wird, Text) und `hinweis`. `quellensteuer_stand` = Datum der letzten Prüfung (JJJJ-MM-TT).
- CleverDividende zeigt die Tabelle unter „Hilfe & FAQ“. Der `qst`-Wert je Aktie muss zum `satz` ihres Landes passen (Ausnahmen wie Australien „fully franked“ stehen im `hinweis`).
- Wird von der Quartalsprüfung kontrolliert; die Actions ändern sie nicht.

## aktien.json

Aktienliste des Aktien-Checks (WPCode-Snippet „CleverFaktor – Aktien-Check“). Nur Stammdaten, keine Kurse –
die kommen im Browser von TradingView. Etwa einmal im Quartal prüfen (Umbenennungen, Delistings, neue Werte).

- `aktien`: je Aktie `n` (Name), `i` (ISIN), `e` (Kürzel für den Euro-Kurs, `GETTEX:…`), `h` (`XETR:…`, `NASDAQ:…` oder
  `NYSE:…`). Mindestens eines von `e` und `h` muss vorhanden sein. Ohne `e` fehlt die Aktie im Vergleich.
- Optional `g` („Womit verdient das Unternehmen Geld?“) und `a` („Wovon hängt das Geschäft ab?“), immer beide zusammen,
  zeitlos und ohne Zahlen. Optional `s`: zusätzliche Suchwörter.
- `b` (Branche) und `l` (Sitz) auf Deutsch, bei jeder Aktie: erscheinen im Unternehmensprofil. Grundlage ist die freie FinanceDatabase
  (MIT-Lizenz), übersetzt und von Hand korrigiert. Fehlt eines, wird nur dieses Feld ausgeblendet.
- `p: 0` wird seit Snippet-Version 1.6 nicht mehr benötigt (früher: TradingView-Profil ausblenden).
- Reihenfolge = Rang in der Suche; die ersten 8 stehen als Knöpfe auf der Seite.
- Die Website lehnt die Datei ab, wenn sie weniger als 100 Aktien enthält oder einem Eintrag Name, ISIN oder Kürzel fehlt.

## quiz-fragen.json und quiz-rueckblick.json

Fragen des Wochenquiz (https://cleverfaktor.de/wochenquiz/, WPCode-Snippet „CleverFaktor – Wochenquiz“).
Jeden Sonntag um 0 Uhr beginnt eine neue Runde, die Website berechnet sie aus dem Datum.

- `start`: Sonntag der ersten Runde (Runde 0). **Nie ändern**, sonst verschieben sich alle Runden.
- Runde n besteht aus: Frage zur Woche, `mittel[2n]`, `mittel[2n+1]`, `knifflig[n]`, `schaetz[n]`. Deshalb
  neue Fragen **nur hinten anhängen**, bestehende nie umsortieren oder löschen (Texte korrigieren ist erlaubt).
  Ist der Vorrat zu Ende, beginnt er von vorn.
- `ueben`: nur für „Weiter üben“ (hier ist die Reihenfolge egal) und als Ersatz, wenn die Frage zur Woche fehlt.
- Auswahlfrage: `id`, `k` (Kategorie), `f` (Frage), `a` (2–4 Antworten), `r` (Index der richtigen, ab 0),
  `e` (Erklärung), `t` und `l` (Text und Adresse des Links, nur eigene Seiten wie `/etf/`), `p: 1` = jährlich prüfen.
- Schätzfrage: `wert`, `min`, `max`, `schritt`, `start` (Startwert des Reglers), `einheit`, `rund` (1 = „rund“ anzeigen),
  optional `teile` (zwei Anteile für den Balken, Summe = `wert`). Richtig ist alles bis 10 % Abweichung.
- `quiz-rueckblick.json`: `runden` mit dem Sonntag (JJJJ-MM-TT) als Schlüssel und je einer Auswahlfrage ohne `id`.
  Es bleiben höchstens die 8 neuesten.
- Prüfen: `python3 tools/quiz_pruefen.py`.

## amex.json

Inhalte des Amex-Kreditkarten-Vergleichs. Monatlich am 5. automatisch geprüft.
Immer genau 4 Zellen je Zeile in fester Reihenfolge: American Express Card,
Blue Card, Gold Card aus Metall, Platinum Card. Zelltypen: offer, main, yes,
no, chips, yeslist. Affiliate-Links, Bilder und Affiliate-Hinweis stehen fest
im Code auf der Website und gehören nicht in diese Datei.

## depot.json

Inhalte des Depot-Vergleichs und des Broker-Finders (eine Datei für beide,
damit Tabelle und Finder nie auseinanderlaufen). Monatlich am 10. automatisch geprüft.

- `stand`: Datenstand als JJJJ-MM-TT (wird auf der Website als TT.MM.JJJJ angezeigt).
- `rows`: Abschnitte (`{"section": "..."}`) und Zeilen (`label`, optional `hint`,
  optional `highlight` für die Aktionszeile). Immer genau 12 Zellen in fester
  Reihenfolge: Trade Republic, Traders Place, SMARTBROKER+, comdirect,
  Consorsbank, Finanzen invest (ehemals finanzen.net ZERO), S Broker, tradegate.direct, XTB, justTRADE, eToro, flatex.
- Zelle = Liste von Teilen `{"t": Typ, "v": Text}`; Zeilenumbruch mit `\n`.
  Typen: `main`, `best` (günstigster Wert, grün), `sub`, `offer`, `nooffer`,
  `check`, `neutral`, `text`, `chips` (mit `items`).
- `finder.broker`: je Broker-ID (`tr`, `tp`, `sb`, `cd`, `cb`, `fz`, `sbr`, `tg`, `xtb`, `jt`, `et`)
  Kosten (`kosten1000`, `sparplanMin`), Punkte (−1 bis 3) und Begründungstexte, `minus`,
  Merkmale für den Finder: `typ` (`neo` oder `bank`), `steuer` (steuereinfach), `giro` (Girokonto beim
  selben Anbieter), `krypto` (echte Kryptos), `kinder` (Kinder-/Junior-Depot), `copy` (CopyTrading) – jeweils true/false.
- `finder.profile`: Empfehlungsprofile.
- Muss zur Tabelle passen: `kosten1000` = Zeile „Beispiel: Aktienkauf für 1.000 €“,
  `sparplanMin` und Sparplan-Texte = Zeile „ETF-Sparplan“, Zinstexte = „Zinsen auf Guthaben“.

## krypto.json

Inhalte des Kryptobörsen-Vergleichs und des Kryptobörsen-Finders. Monatlich am 15.
automatisch geprüft.

- `rows`: Zeilen mit `label`, optional `highlight`, immer genau 9 Zellen: OKX, Bitvavo,
  BISON, Crypto.com, Kraken, eToro, Trade Republic, Coinbase, 21bitcoin.
  Zelltypen: `main`, `sub`, `offer`, `yes`, `no`, `text`, `chips`, `pros`, `cons`.
- `hinweis`, `footnotes` (¹–⁴): Texte unter der Tabelle.
- `finder.ex`: je Börse (IDs: `okx`, `bitvavo`, `bison`, `cryptocom`, `kraken`, `etoro`,
  `traderepublic`, `coinbase`, `21bitcoin`) `kosten500`, `kostenText` (Kraken zusätzlich `kosten500Pro`,
  `kostenTextPro`), `pay` (`sepa`, `card`, `paypal`), `minus`.
- `finder.punkte`: Bewertung je Antwort `[Punkte, Begründung]`.
- `finder.einzahlung_hinweis`: Gebührenbeispiele für Karte (`card`) und PayPal (`sonst`).
- Muss zur Tabelle passen: `kosten500` = Zeile „Kosten pro 500 € Kauf“,
  Gebührenbeispiele = Fußnote ⁴.

## tagesgeld.json

Inhalte des Tagesgeld-Vergleichs. Monatlich am 25. automatisch geprüft.

- `stand`: Datenstand als JJJJ-MM-TT.
- `banken`: Zinsdaten je Bank (IDs `consorsbank`, `bankofscotland`, `comdirect`, `traderepublic`, `ing`, `dkb`):
  `zins_aktion` (Zahl in %, `null` = keine Aktion), `aktion_monate` (Dauer ab Eröffnung) **oder**
  `aktion_bis` (fester Endtermin JJJJ-MM-TT, dann `aktion_monate` = 0), `max_aktion` (€), `zins_basis` (% nach der Aktion).
  Daraus berechnet die Website die Zeilen „Ø Zins im 1. Jahr“ und „Zinsertrag 1. Jahr bei 10.000 €“ selbst.
- `rows`: Zeilen mit `label`, optional `highlight`; immer genau 6 Zellen in fester Reihenfolge:
  Consorsbank, Bank of Scotland, comdirect, Trade Republic, ING, DKB. Zeilen mit `calc` (`schnitt`, `ertrag`)
  haben keine Zellen. Zelltypen: `main`, `best`, `sub`, `offer`, `yes`, `no`, `text`, `list` (mit `items`).
- Muss zusammenpassen: Zahlen in `banken` = Zeilen „Aktionszins“, „Dauer Aktionszins“, „Höchstbetrag“, „Zins danach“.

## girokonto.json

Inhalte des Girokonto-Vergleichs. Monatlich am 28. automatisch geprüft.

- `stand`: Datenstand als JJJJ-MM-TT.
- `rows`: Zeilen mit `label`, optional `highlight`; immer genau 5 Zellen in fester Reihenfolge:
  DKB, ING, Consorsbank, comdirect, N26. Zelltypen: `main`, `best` (grün, günstigster Wert der Zeile),
  `sub`, `offer`, `yes`, `no`, `text`, `list` (mit `items`).
- `hinweis`, `footnotes` (¹ Neukunden-Prämie, ² Einlagensicherung).

Für beide gilt: Affiliate- und Partnerlinks, Logos, Überschriften und Werbehinweise
stehen fest im Code auf der Website und gehören nicht in diese Dateien. Anbieter
nicht hinzufügen, entfernen oder umsortieren (das geht nur zusammen mit dem Code).
Nur Angaben aus offiziellen Preis- und Leistungsverzeichnissen bzw. Gebührenseiten
der Anbieter übernehmen. Im Zweifel den bisherigen Wert stehen lassen.

## kalender-archiv/ (vergangene Börsenwochen)

Kopien früherer Stände von `wochenkalender.json`, Dateiname = `week_start` der Woche (`JJJJ-MM-TT.json`, Montag). Das Plugin „CleverFaktor News“ zeigt daraus im Reiter „Börsentermine“ die Vorwoche und die Woche davor.

- Die Samstags-Aufgabe „CleverFaktor Wochenkalender (Samstag, neue Woche)“ kopiert vor dem Aufbau der neuen Woche die bisherige `wochenkalender.json` unverändert nach `kalender-archiv/<week_start>.json`.
- Es bleiben höchstens die 4 neuesten Dateien; ältere werden gelöscht.

## news/ (CleverFaktor News)

Automatische Marktberichte für https://cleverfaktor.de/news/. Eine geplante Claude-Aufgabe schreibt
Di–Sa gegen 2:45 Uhr (deutsche Zeit) eine Datei, das WordPress-Plugin „CleverFaktor News“ holt sie
stündlich ab und legt einen Beitrag an. Kurse stehen NICHT in den Dateien – den Kurs-Kasten erzeugt
das Plugin aus den CleverFaktor-Marktdaten.

- `news/index.json`: `{"version": 1, "dateien": ["JJJJ-MM-TT-markt-kompakt.json", ...]}`, neueste zuerst,
  höchstens 30 Einträge. Ältere Dateien werden gelöscht (die Beiträge stehen dann schon in WordPress).
- Dateiname = `id` + `.json`, `id` = `JJJJ-MM-TT-markt-kompakt` oder `JJJJ-MM-TT-wochenrueckblick`
  (Datum = Tag der Erstellung).
- Felder: `id`, `typ` (`markt-kompakt` | `wochenrueckblick`), `erstellt` (ISO 8601 mit Zeitzone),
  `bezug_von`, `bezug_bis` (JJJJ-MM-TT; Markt kompakt: beide = berichteter Handelstag; Wochenrückblick:
  Montag und Freitag der Woche), `titel` (max. 110 Zeichen), `lead` (1–2 Sätze, max. 400),
  `beschreibung` (Meta-Beschreibung für Google, max. 160), `themen` (2–6 Einträge `{titel, absaetze[1–4]}`),
  `eingeordnet` (1–3 Absätze „Clever eingeordnet“), `ausblick` (`{datum, text}`, max. 8),
  `quellen` (`{name, url}`, nur https, 1–12).
- Nur Klartext, kein HTML. Das Plugin übernimmt jede Datei genau einmal und überschreibt nie einen
  vorhandenen Beitrag. Dateien, die älter als 3 Tage sind, werden nicht mehr veröffentlicht.
