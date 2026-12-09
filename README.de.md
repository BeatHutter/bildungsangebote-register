# Bildungsangebote-Register

[English](README.md) · **Deutsch**

Ein Register öffentlicher und gemeinnütziger Bildungsangebote für Kinder, Jugendliche und Familien. Eine Pipeline holt die Angebote regelmässig von den Websites der Anbieter ab, ein Sprachmodell bringt sie in eine feste Struktur, und eine Redaktion gibt sie frei. Eltern und Jugendliche finden sie danach über eine Suche in Alltagssprache. Pilotgebiet ist die Stadt Zürich, später der ganze Kanton.

> **Status (08.12.2026): Pilot in Entwicklung.** Pipeline, Redaktion und Website sind gebaut und laufen lokal. Der Betrieb auf einem eigenen Server und die öffentliche Website für Familien folgen. Dieses Repository enthält vorerst die Dokumentation und die Projektseite, der Code folgt später in Auszügen.

Projektseite: <https://bildungsangebote.bh-automation.cloud>

## Ausgangslage

In Zürich gibt es Hunderte Angebote für Kinder und Jugendliche: Nachhilfe und Aufgabenhilfe, Berufswahl, Musik und Werken, Sport, Beratung, Kurse für Eltern. Sie stammen von Stadt und Kanton, Gemeinschaftszentren, Bibliotheken, Vereinen und Stiftungen. Jeder Anbieter veröffentlicht auf seiner eigenen Website, in eigener Form, oft als PDF oder in einer Kurssoftware. Eine Übersicht über alle gibt es nicht. Wer für sein Kind etwas sucht, muss wissen, wo er schauen soll.

Für den Pilot wurden über 400 Quellen geprüft und je einer Abholmethode zugeordnet. Viele Seiten sind gleich aufgebaut, andere brauchen einen Browser, wieder andere veröffentlichen nur Dokumente. Ein Teil ändert sich selten und lässt sich besser von Hand pflegen.

## Was das System kann

- **Angebote sparsam abholen.** Für häufige Seitenvorlagen gibt es feste Adapter, die ganz ohne Sprachmodell auskommen. Bei den übrigen Seiten liest ein Sprachmodell den bereinigten Text. Unveränderte Seiten erkennt ein Hash-Vergleich, sie kosten keine Tokens. Ein Tagesbudget stoppt die Ausgaben hart.
- **JavaScript-Seiten und Dokumente lesen.** Seiten, die sich erst im Browser aufbauen, holt Playwright ab. PDF- und Word-Programme liest Apache Tika.
- **Vor jedem Abruf das Recht prüfen.** Die robots.txt gilt, auch wenn sie nur KI-Crawler sperrt. Eine gesperrte Quelle wird gar nicht abgerufen und landet auf einer Nachfassliste.
- **Qualität und Dubletten prüfen.** Fehlende Angaben zu Kosten, Zugang oder Ort werden markiert. Dasselbe Angebot aus mehreren Quellen wird erkannt und zusammengeführt, dabei hat die Seite des Anbieters Vorrang.
- **Redaktion mit Freigabe.** Kein neues Angebot erscheint ohne menschliche Freigabe. Was die Redaktion von Hand korrigiert, bleibt gesperrt: Die Pipeline überschreibt es nicht und meldet neue Werte als Vorschlag. Grenzfälle zur Aufnahmeregel werden mit Begründung gesammelt.
- **Suchen in Alltagssprache.** Eine Anfrage wie «gratis Fussball für 10-Jährige in Oerlikon» wird in Filter übersetzt. Fällt das Sprachmodell aus oder ist das Budget aufgebraucht, übernimmt eine regelbasierte Auswertung. Dazu kommen Facettenfilter und ein Wegweiser mit vier Fragen.

## Wie es funktioniert

```mermaid
flowchart LR
    Q[Quellen<br/>Websites, PDFs] --> G[Rechtsprüfung<br/>robots.txt]
    G -->|gesperrt| N[Nachfassliste]
    G -->|erlaubt| M[Methodenkatalog<br/>M3–M6, M8]
    M --> H{Inhalt<br/>geändert?}
    H -->|nein| S[0 Tokens]
    H -->|ja| E[Extraktion<br/>Adapter oder<br/>Sprachmodell mit Schema]
    E --> V[Qualität und<br/>Dubletten]
    V --> R[Redaktion<br/>Freigabe]
    R --> D[(Register)]
    D --> W[Website<br/>Suche, Wegweiser]
```

1. **Quellenregister:** Jede Quelle hat eine Abholmethode, eine Welle und eine Frequenz. Die Methoden reichen von festen Adaptern über HTTP- und Browserabruf bis zum Lesen von Dokumenten.
2. **Rechtsprüfung:** Vor jedem Abruf prüft ein Wächter die robots.txt. Jede Grenze wird im Abholprotokoll vermerkt.
3. **Hash-Vergleich:** Pro Seite und pro Angebot wird ein Hash gespeichert. Nur geänderte Inhalte gehen weiter.
4. **Extraktion:** Feste Adapter oder ein günstiges Sprachmodell mit strengem Ausgabeschema. Persönliche Mailadressen und ähnliche Angaben werden entfernt, bevor etwas gespeichert wird. Kurzbeschreibungen schreibt das Modell in eigenen Worten.
5. **Qualität und Redaktion:** Regeln prüfen Pflichtangaben und Alter, Dubletten werden vorgeschlagen, die Redaktion gibt frei.
6. **Website:** Server-seitig gerendert, ohne Konten und ohne Tracking.

Ein Hintergrunddienst führt die Abholläufe, die Ablaufprüfung und die Linkprüfung täglich aus.

## Stand

| Messgrösse | Wert |
| --- | ---: |
| Geprüfte Quellen in der Quellenanalyse | über 400 |
| Kernquellen der ersten Welle | 54 |
| Bereiche (z. B. Lernen und Nachhilfe, Bewegung und Sport) | 6 |
| Automatische Tests Backend | 220 |
| Automatische Tests Frontend | 59 |

Messwerte zur Qualität der Extraktion folgen nach den ersten vollständigen Läufen.

## Technik

| Bereich | Eingesetzt |
| --- | --- |
| Backend und Pipeline | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, httpx |
| Abruf | Playwright für JavaScript-Seiten, Apache Tika für Dokumente |
| Sprachmodelle | günstige Modelle über eine OpenAI-kompatible Schnittstelle, Anbieter austauschbar |
| Adressen | Swisstopo GeoAdmin, Zuordnung zu Kreis und Quartier |
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS |
| Datenbank | PostgreSQL, Datenmodell angelehnt an Open Referral HSDS; pgvector für semantische Suche geplant |
| Betrieb | geplant: Docker Compose hinter Traefik auf eigenem Server |

Der Kern ist von der Themen-Konfiguration getrennt. Bereiche, Aufnahmeregel, Wegweiser und Prompts liegen in Konfigurationsdateien, damit derselbe Kern später auch für andere Themen dienen kann.

## Governance

Die Grundsätze sind auf der [Projektseite](https://bildungsangebote.bh-automation.cloud/#grundsaetze) ausführlicher beschrieben:

- **Die robots.txt gilt.** Auch eine Sperre nur für KI-Crawler wird befolgt. Logins, Captchas und Bot-Prüfungen werden nicht umgangen.
- **Fakten übernehmen, Texte selbst schreiben.** Übernommen werden Titel, Datum, Ort und Preis. Beschreibungen entstehen in eigenen Worten und sind als KI-generiert markiert.
- **Keine Personendaten.** Sie werden entfernt, bevor etwas gespeichert wird, und eine Freigabe mit Personendaten ist gesperrt.
- **Ein Mensch gibt frei.** Die Pipeline schlägt vor, die Redaktion entscheidet.
- **KI nur, wo sie nötig ist.** Feste Adapter und Hash-Vergleich zuerst, Tagesbudget als harte Grenze.
- **Keine Konten, kein Tracking** auf der öffentlichen Website.

## Was in diesem Repository liegt

| Pfad | Inhalt |
| --- | --- |
| `README.md`, `README.de.md` | Diese Übersicht auf Englisch und Deutsch |
| [`documentation/architecture.md`](documentation/architecture.md#deutsche-fassung) | Schichten, Datenfluss, Komponenten |
| [`documentation/pipeline.md`](documentation/pipeline.md#deutsche-fassung) | Methodenkatalog, Hash-Vergleich, Budget, Abholprotokoll |
| [`documentation/decisions.md`](documentation/decisions.md#deutsche-fassung) | Die wichtigsten Designentscheide mit Begründung |
| [`documentation/legal-considerations.md`](documentation/legal-considerations.md#deutsche-fassung) | robots.txt, Urheberrecht, Personendaten |
| `docs/` | Die Projektseite (GitHub Pages), Deutsch und Englisch |
| `CHANGELOG.md` | Änderungen an diesem Repository |
| `SECURITY.md` | Melden von Sicherheitslücken |
| `LICENSE` | Lizenz |

Die Dokumente unter `documentation/` enthalten eine englische und eine deutsche Fassung in derselben Datei.

Nicht veröffentlicht werden die Quellenanalyse, die abgeholten Angebotsdaten und interne Arbeitsunterlagen.

## Lizenz

Code unter der MIT-Lizenz, Texte und Bilder dieses Repositorys unter CC BY 4.0. Details in [`LICENSE`](LICENSE).

## Kontakt

Beat Hutter · [LinkedIn](https://www.linkedin.com/in/beat-hutter-2687414b/) · [Projektseite](https://bildungsangebote.bh-automation.cloud)
