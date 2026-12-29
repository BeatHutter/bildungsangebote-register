# Bildungsangebote-Register

[English](README.md) · **Deutsch**

Zentrales Register und Website für Bildungsangebote für Kinder, Jugendliche und deren Eltern. Eine KI liest die Websites der Anbieter und füllt, kombiniert mit deterministischen Regeln, eine strukturierte Datenbank. Diese lässt sich mit Filtern, über einen Wegweiser oder in natürlicher Sprache durchsuchen. Pilotgebiet ist die Stadt Zürich, später der ganze Kanton.

> **Work in Progress (29.12.2026).** Pipeline, Redaktion und Website laufen passwortgeschützt mit PostgreSQL auf einem eigenen Linux-Server, inklusive automatischer Auslieferung und nächtlicher verschlüsselter Sicherung. Die öffentliche Website für Familien folgt. Dieses Repository enthält die Dokumentation, die Projektseite und einen [Code-Auszug](code/README.md#deutsch), der für sich allein läuft.

Projektseite: <https://bildungsangebote.bh-automation.cloud>

## Screenshots

| Suche und Filter | Wegweiser | Prüfseite der Redaktion |
| --- | --- | --- |
| [![Suchseite mit erkannten Filtern und passendem Angebot](docs/assets/website.webp)](docs/assets/website.webp) | [![Wegweiser, erster von vier Schritten](docs/assets/wegweiser.webp)](docs/assets/wegweiser.webp) | [![Prüfseite mit Ampel, Empfehlung und Begründung](docs/assets/redaktion.webp)](docs/assets/redaktion.webp) |

Die Screenshots zeigen Beispieldaten.

## Ausgangslage

In der Stadt Zürich gibt es Hunderte Bildungsangebote: Nachhilfe und Aufgabenhilfe, Berufswahl, Musik und Werken, Sport, Beratung, Kurse für Eltern. Sie stammen von Stadt und Kanton, Gemeinschaftszentren, Bibliotheken, Vereinen und Stiftungen. Jeder Anbieter veröffentlicht auf seiner eigenen Website, mit eigenem Aufbau und eigenen Regeln für die Pflege der Inhalte. Eine Übersicht über alle gibt es nicht. Wer für sein Kind ein Angebot sucht, investiert viel Zeit in die Suche.

Für den Pilot wurden über 400 Quellen analysiert und je einer Abrufmethode zugeordnet.

## KI-Funktionen und Leitplanken

Die Projektseite zeigt den [Weg eines Angebots Schritt für Schritt](https://bildungsangebote.bh-automation.cloud/#ablauf) und die [Hauptfunktionen mit Herausforderung und Lösungsansatz](https://bildungsangebote.bh-automation.cloud/#funktionen).

- **Zweistufige Extraktion.** Zur Übersicht lädt die Pipeline verlinkte Detailseiten nach, behält den Artikelkopf und liest aufklappbare Terminlisten (`data-content`). Getrennte Laufzeitfelder (`von`/`bis`) und ein strenges Pydantic-Schema halten Termine sauber. Termine werden nur übernommen, wenn sie auf der Seite stehen, und nie aus Regeln berechnet.
- **KI-Aufnahmeprüfung mit Grenzfällen.** Das Modell prüft jedes Angebot einzeln gegen fünf Aufnahmefragen und bezieht entschiedene Grenzfälle als Vorlage ein. Ergebnis ist eine Empfehlung (aufnehmen, unklar oder ablehnen) mit Begründung pro Kriterium.
- **Isolierter Zweit-Prompt (heute durch Ampel ersetzt).** Eine Zusatzprüfung auf «klare Fälle» lief bewusst getrennt auf reinen Angebotsfakten, weil Messungen ein Abfärben bei kombiniertem Aufruf zeigten. Im Betrieb ist sie zugunsten der festen Ampel (Grün, Gelb, Rot) abgeschaltet.
- **Belegpflicht gegen Halluzinationen.** Fester Programmcode prüft Alterszahlen gegen den bereinigten Seitentext und verwirft unbelegte Werte. Schulstufen übersetzt deterministische Logik; blosse Überschriften wie «Kosten und Anmeldung» werden aussortiert.
- **Seitensuche, Sitemap-Vorfilter und Gedächtnis.** Die KI durchsucht Sitemaps und Menüs nach Einstiegspunkten und meldet verlinkte Drittanbieter (gegen echte Links geprüft). Bei grossen Sammelquellen filtert Code die Sitemap vorab ohne KI. Pro Anbieter gehen Aufnahmebereich und Ausschlüsse bereinigt ans Modell; bereits abgelehnte Angebote merkt sich das System.
- **Lernen aus Entscheiden.** Ablehnungen mit Regelnummer, entschiedene Grenzfälle und Anbieter-Profile gehen als Kontext in die nächste Beurteilung ein (In-Context Learning). Ändert sich ein Kriterium, verlieren Ablehnungen, die darauf beruhen, ihre Wirkung.
- **Evaluationen.** Nach Änderungen an den Kriterien beurteilt das Modell bereits entschiedene Angebote erneut. Die menschlichen Entscheide sind die Referenz, Abweichungen werden mit Regelnummer ausgewiesen.
- **Suche in natürlicher Sprache.** Übersetzt freie Suchanfragen in sichtbare, einzeln abwählbare Filter, inklusive Alters- und Schulstufen ohne exakte Alterszahl. Eigenes Tagesbudget und regelbasierter Rückfall bei Ausfall oder erschöpftem Budget.

## Weitere Fähigkeiten

- **Rechtsprüfung vor jedem Abruf.** Die robots.txt gilt, auch wenn sie nur KI-Crawler sperrt. Eine gesperrte Quelle wird ausgelassen und landet auf einer Nachfassliste.
- **Sparsamer Abruf.** Feste Adapter ohne KI für häufige Seitenvorlagen, Playwright für JavaScript-Seiten, Apache Tika für PDF- und Word-Programme, Hash-Vergleich und Tagesbudget als harte Grenze.
- **Qualität und Redaktion.** Vierstufiges Datenmodell (Rechtsträger → Anbieter → Quellen → Angebote und Termine), Anbieter-Karten, Dubletten mit Vorrang des Anbieters, Feldsperren für Handkorrekturen, Entscheidungsregister und dauerhafte Prüfnotizen.

## Wie es funktioniert

```mermaid
flowchart LR
    Q[Quellen<br/>Websites, Sitemaps] --> G[Rechtsprüfung<br/>robots.txt]
    G -->|gesperrt| N[Nachfassliste]
    G -->|erlaubt| P[Sitemap-Vorfilter<br/>ohne KI]
    P --> M[Methodenkatalog<br/>M3–M6, M8]
    M --> H{Inhalt<br/>geändert?}
    H -->|nein| S[0 Tokens]
    H -->|ja| E[Extraktion<br/>Adapter / LLM + Detailseiten]
    E --> B[Belegpflicht &amp;<br/>Anbieter-Kontext]
    B --> I[Aufnahmeprüfung &amp;<br/>Ablehnungsgedächtnis]
    I --> R[Redaktion<br/>Ampel &amp; Freigabe]
    R --> D[(PostgreSQL)]
    D --> W[Website<br/>Suche, Wegweiser]
```

1. **Quellenregister und Einstiegspunkt-Suche:** Jede Quelle hat eine Abholmethode, eine Welle und eine Frequenz. Eine KI-gestützte Seitensuche hilft, neue Einstiegspunkte und verlinkte Drittanbieter zu finden.
2. **Rechtsprüfung und Vorfilter:** Vor jedem Abruf prüft ein Wächter die robots.txt. Bei grossen Sammelquellen sortiert ein Sitemap-Vorfilter ohne KI vorab aus.
3. **Abruf und Hash-Vergleich:** HTTP, Playwright oder Apache Tika holen den Inhalt inklusive Artikelkopf und Termin-Popovers. Nur geänderte Inhalte gehen weiter.
4. **Extraktion und Belegpflicht:** Feste Adapter oder ein Sprachmodell mit strengem Pydantic-Schema lesen Übersicht und Detailseiten. Code prüft Altersangaben gegen den Text, entfernt blosse Überschriften und streicht persönliche Angaben vor dem Speichern.
5. **Kontext, Aufnahmeprüfung und Gedächtnis:** Das Modell nutzt den bereinigten Anbieter-Kontext, entschiedene Grenzfälle und das Ablehnungsgedächtnis, bewertet die fünf Aufnahmefragen und schreibt eine Kurzbeschreibung in eigenen Worten.
6. **Redaktion und Website:** Die Redaktion sieht Ampel, Empfehlung und Grund, sperrt Handkorrekturen und gibt frei. Die Website liefert das Ergebnis server-seitig gerendert im austauschbaren Brand-Paket, ohne Konten und ohne Tracking.

Ein Hintergrunddienst für den täglichen Abruf, die Ablaufprüfung und die Linkprüfung ist gebaut. Er wird mit dem Regelbetrieb aktiviert.

## Stand

| Messgrösse | Wert |
| --- | ---: |
| Geprüfte Quellen in der Quellenanalyse | über 400 |
| Bereiche (z. B. Lernen und Nachhilfe, Bewegung und Sport) | 6 |
| Automatische Tests Backend (`pytest`) | über 1'000 |
| Automatische Tests Frontend (`vitest`) | 165 |
| Automatische Skripttests Infrastruktur (Bats) | 37 |

**Praxisstand:** Nach der ersten Welle realer Quellen und dem Ausbau grosser Sammelquellen mit Sitemap-Vorfilter läuft die Anwendung mit PostgreSQL passwortgeschützt auf einem eigenen Linux-Server. Die Website für Familien ist noch nicht öffentlich.

## Technik

| Bereich | Eingesetzt |
| --- | --- |
| Backend und Pipeline | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, httpx |
| Abruf | Sitemap-Vorfilter, Playwright für JavaScript-Seiten, Apache Tika für Dokumente |
| Sprachmodelle | Kimi K2.6 (Moonshot AI) über eine OpenAI-kompatible Schnittstelle, Anbieter austauschbar; festes Schema und Belegprüfung |
| Adressen | Swisstopo GeoAdmin, Zuordnung zu Kreis und Quartier |
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS, austauschbares Brand-Paket |
| Datenbank | PostgreSQL, vierstufiges Modell (Rechtsträger → Anbieter → Quellen → Angebote und Termine), angelehnt an Open Referral HSDS; pgvector geplant |
| Betrieb | Docker Compose hinter Traefik auf eigenem Linux-Server (passwortgeschützt), GitHub Actions/GHCR mit automatischem Rückfall, nächtliches restic-Backup nach Cloudflare R2 |
| Entwicklung | Claude Code und Google Antigravity, VS Code, Git und GitHub |

Der Kern ist von der Themen-Konfiguration getrennt. Bereiche, Aufnahmeregel, Schulstufen, Wegweiser und Prompts liegen in Konfigurationsdateien, damit derselbe Kern später auch für andere Themen dienen kann.

## Governance

Die Grundsätze sind auf der [Projektseite](https://bildungsangebote.bh-automation.cloud/#grundsaetze) ausführlicher beschrieben:

- **Zugriff nur, wo er erlaubt ist.** Die robots.txt wird vor jedem Abruf befolgt, auch wenn sie nur KI-Crawler ausschliesst.
- **Nachvollziehbare Herkunft.** Jedes Angebot ist mit seiner Quelle verknüpft. Abrufe und Entscheide werden protokolliert.
- **Faktentreue und Kennzeichnung.** Fakten stammen von der Website des Anbieters, fehlende Angaben bleiben leer. Altersangaben prüft der Code gegen den Seitentext, Termine kontrolliert vorerst der Mensch. Die Kurzbeschreibung verfasst die KI, sie ist entsprechend gekennzeichnet.
- **Datenschutz.** Personendaten werden vor dem Speichern entfernt, eine zweite Prüfung blockiert sonst die Freigabe. Die Website kommt ohne Konten und ohne Tracking aus.
- **Schutz von System und Daten.** Persönliche Logins, verschlüsselte nächtliche Sicherung, automatischer Rückfall bei fehlerhafter Auslieferung.

## Was in diesem Repository liegt

| Pfad | Inhalt |
| --- | --- |
| `README.md`, `README.de.md` | Diese Übersicht auf Englisch und Deutsch |
| [`code/`](code/README.md#deutsch) | Auszug aus der Pipeline, mit Tests: robots.txt-Prüfung, Hash-Vergleich, Sprachmodell mit Budget, Personendaten, Prüfregeln, Dubletten |
| [`documentation/architecture.md`](documentation/architecture.md#deutsche-fassung) | Schichten, Datenfluss, Betrieb und Komponenten |
| [`documentation/pipeline.md`](documentation/pipeline.md#deutsche-fassung) | Methodenkatalog, Vorfilter, KI-Aufnahmeprüfung, Belegpflicht und Budget |
| [`documentation/decisions.md`](documentation/decisions.md#deutsche-fassung) | Die 16 wichtigsten Designentscheide mit Begründung |
| [`documentation/legal-considerations.md`](documentation/legal-considerations.md#deutsche-fassung) | robots.txt, Urheberrecht, Personendaten |
| `docs/` | Die Projektseite (GitHub Pages), Deutsch und Englisch |
| `CHANGELOG.md` | Änderungen an diesem Repository |
| `SECURITY.md` | Melden von Sicherheitslücken |
| `LICENSE` | Lizenz |

Die Dokumente unter `documentation/` enthalten eine englische und eine deutsche Fassung in derselben Datei.

Nicht veröffentlicht werden die vollständige Anwendung, die Quellenanalyse, die abgeholten Angebotsdaten und interne Arbeitsunterlagen.

## Lizenz

Code unter der MIT-Lizenz, Texte und Bilder dieses Repositorys unter CC BY 4.0. Details in [`LICENSE`](LICENSE).

## Kontakt

Beat Hutter · [LinkedIn](https://www.linkedin.com/in/beat-hutter-2687414b/) · [Projektseite](https://bildungsangebote.bh-automation.cloud)
