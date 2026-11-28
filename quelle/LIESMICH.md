# Quellen der Fit-Waage

Die Web-App (`index.html` im Hauptordner) wird gebaut aus:

- `fit-waage-claude.html`: die Grundversion (läuft auch als Claude-Seite)
- `make_web.py`: macht daraus die Web-App mit Supabase-Anmeldung, Konto und Benutzerverwaltung
- `web_premium.py`: Premium-Funktionen (Foto vom Essen, Barcode-Scan, Premium-Verwaltung)

Bauen: `python3 quelle/make_web.py quelle/fit-waage-claude.html index.html`
