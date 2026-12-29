# Changelog

Alle wesentlichen Änderungen an diesem Repository. Das Format folgt [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), die Versionsnummern folgen [Semantic Versioning](https://semver.org/lang/de/). Bis Code veröffentlicht ist, bleiben die Versionen unter 1.0.0.

## [Unreleased]

### Geändert

- Projektseite (DE und EN) nach einem Detail-Review inhaltlich und sprachlich neu aufgebaut: Website und Redaktion als getrennte Abschnitte, Ablauf mit Kennzeichnung von Programmcode, Sprachmodell und Mensch, neuer Abschnitt zum Lernen aus Entscheiden, Hauptfunktionen mit Herausforderung und Lösungsansatz, Tests und Evaluationen, Governance auf fünf Grundsätze gestrafft.
- Eingesetztes Sprachmodell genannt (Kimi K2.6), neue Screenshots inklusive Wegweiser. READMEs angeglichen.
- Projektseite (DE und EN) sprachlich und im Aufbau an die Seiten Enterprise AI Lab und Museum-RAG angeglichen: ein durchgehendes Beispiel, Fachbegriffe erklärt, Tabelle mit Messwerten statt der KI-Karten.
- Projektseite: Anstoss zum Projekt und Aufwand (rund 60 Stunden) ergänzt.
- Umgang mit robots.txt einheitlich formuliert: Botsperren gemäss robots.txt werden respektiert.
- Berichtigt: Der tägliche Hintergrunddienst ist gebaut, aber noch nicht eingeschaltet. Bei Terminen gibt es noch keine Prüfung im Code, dass sie auf der Seite stehen.

## [0.3.0] – 2026-12-29

### Geändert

- Projektseite (DE und EN): neuer zweispaltiger Abschnitt zur KI-Architektur (zweistufige Extraktion, KI-Aufnahmeprüfung, isolierter Zweit-Prompt mit Ablösung durch die Ampel, Belegpflicht gegen Halluzinationen, Sitemap-Vorfilter und Gedächtnis, Suche in Alltagssprache).
- Neue Demo-Screenshots für Website (neues Brand-Paket mit erkannten Filtern) und Redaktion (Ampeln, KI-Aufnahme-Empfehlung und Begründung).
- READMEs, Architektur-, Pipeline-, Entscheidungs- und Datenschutzdokumente: Stand 29.12.2026, containerisierter Betrieb auf eigenem Linux-Server mit PostgreSQL, CI/CD-Rückfall und R2-Backup, vierstufiges Datenmodell, vier neue Designentscheide (13–16) und 1'043 automatische Tests.
- Tech-Stack «Entwicklung» ohne Modell-Versionsnummer formuliert.

## [0.2.0] – 2026-12-15

### Hinzugefügt

- Code-Auszug unter `code/`, für sich lauffähig und mit Tests: robots.txt-Prüfung, Hash-Vergleich, Sprachmodell-Anbindung mit Tagesbudget, Entfernen von Personendaten, Prüfregeln und Dublettenerkennung.
- Screenshots im README.

### Geändert

- README und Projektseite: Stand nach der ersten Welle mit echten Quellen, aktuelle Testzahlen.

## [0.1.0] – 2026-12-09

### Hinzugefügt

- Projektseite auf Deutsch und Englisch mit Datenschutzerklärung, veröffentlicht über GitHub Pages unter <https://bildungsangebote.bh-automation.cloud>.
- README auf Englisch und Deutsch: Ausgangslage, Funktionen, Ablauf, Stand, Technik und Grundsätze.
- Dokumentation unter `documentation/`, jeweils Englisch und Deutsch in einer Datei: Architektur, Abhol-Pipeline mit Methodenkatalog, zwölf Designentscheide und rechtliche Überlegungen.
- Lizenz (MIT für Code, CC BY 4.0 für Texte und Bilder) und Hinweise zum Melden von Sicherheitslücken.
