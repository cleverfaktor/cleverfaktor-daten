# tools/social – Wochenendposts für Instagram und TikTok

- `wochenende.py fakten` – Zahlen der Woche prüfen und anzeigen
- `wochenende.py bilanz texte.json ordner` – Wochenbilanz (Titelbild, Indizes, Aktien, Krypto, optional Quartalszahlen, Fear & Greed)
- `wochenende.py dividenden JJJJ-MM-TT` – Dividenden-Kandidaten der Woche ab diesem Montag
- `wochenende.py termine termine.json ordner` – Börsentermine (2 Seiten) und Dividendentermine
- Muster für die Eingabedateien: `beispiele/`
- `social/basis.json` – Vergleichskurse der letzten Wochenbilanz, nach jedem Samstagslauf durch `neue-basis.json` ersetzen
- Benötigt: Python, Playwright mit Chromium, Schriften Anton und Poppins. Flaggen: flag-icons (MIT), Symbole: Lucide (ISC)
