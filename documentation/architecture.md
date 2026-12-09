# Architecture

[Deutsche Fassung](#deutsche-fassung)

## Overview

The system has three parts: a collection pipeline, an editorial interface and a public website. All three share one database. A background worker runs the pipeline every day.

```mermaid
flowchart TB
    subgraph Pipeline
        SR[Source register] --> LG[Legal guard<br/>robots.txt]
        LG --> MC[Method catalogue<br/>M3–M6, M8]
        MC --> HC[Hash check]
        HC --> EX[Extraction and enrichment]
        EX --> QV[Quality rules<br/>duplicate detection]
    end
    QV --> DB[(PostgreSQL)]
    DB <--> RV[Editorial interface<br/>/review]
    DB --> API[Public API]
    API --> WEB[Website<br/>Next.js, SSR]
    WK[Background worker<br/>daily] --> SR
```

## Layers

| Layer | Content | Status |
| --- | --- | --- |
| Sources | Websites, course booking systems, PDF programmes of over 400 providers | in use |
| Legal guard | robots.txt including AI crawler rules, cookie banners only when content is hidden | in use |
| Method catalogue | fixed adapters, HTTP and browser fetching, document reading, watcher for rarely changing offerings | in use (M3–M6, M8); M1, M2, M7 planned |
| Extraction | fixed adapters or a language model with a Pydantic schema, personal data removed before storage | in use |
| Enrichment | short description in original words, domain assignment, geocoding via Swisstopo | in use |
| Quality | deterministic rules, duplicate detection, circuit breaker for sources that suddenly deliver far fewer offerings | in use |
| Editorial | review queue, field locks, merge, borderline cases, feedback | in use |
| Register | PostgreSQL, data model based on Open Referral HSDS | in use (SQLite locally) |
| Website | faceted search, everyday-language search, four-question guide, detail pages, anonymous feedback | in use (locally) |
| Operations | Docker Compose behind Traefik on a dedicated server | planned |

## Data model

The model follows the concepts of Open Referral HSDS without copying all its tables. Providers correspond to HSDS organisations, offerings to services, and occurrences hold concrete dates of courses and events. An offering can be linked to several sources; the provider's own page takes precedence when they disagree. A field `targets_parents` marks offerings for parents. Each fetch is logged with hash, token usage, cost and any limit encountered.

## Topic configuration

Domains, inclusion rule, guide questions and prompts live in configuration files under `config/purpose/bildung/`. Region and canton are data fields or settings, never part of names in the code. The same core could later serve another topic without code changes in the pipeline.

## Background worker

A lightweight Python worker runs once a day in the Europe/Zurich time zone: collect due sources, check expired dates and long-running offerings, check links. A file lock prevents overlapping runs. Each job runs in isolation, so a budget stop in collection does not block the expiry check. A heavier orchestrator such as Prefect is noted as a later option.

---

## Deutsche Fassung

### Überblick

Das System hat drei Teile: eine Abhol-Pipeline, eine Redaktionsoberfläche und eine öffentliche Website. Alle drei nutzen dieselbe Datenbank. Ein Hintergrunddienst startet die Pipeline täglich.

### Schichten

| Schicht | Inhalt | Stand |
| --- | --- | --- |
| Quellen | Websites, Kurssoftware, PDF-Programme von über 400 Anbietern | in Betrieb |
| Rechtsprüfung | robots.txt inklusive KI-Crawler-Regeln, Cookie-Banner nur, wenn der Inhalt sonst verborgen bleibt | in Betrieb |
| Methodenkatalog | feste Adapter, HTTP- und Browserabruf, Dokumente lesen, Wächter für selten ändernde Angebote | in Betrieb (M3–M6, M8); M1, M2, M7 geplant |
| Extraktion | feste Adapter oder Sprachmodell mit Pydantic-Schema, Personendaten vor dem Speichern entfernt | in Betrieb |
| Anreicherung | Kurzbeschreibung in eigenen Worten, Zuordnung zum Bereich, Adressen über Swisstopo | in Betrieb |
| Qualität | feste Regeln, Dublettenerkennung, Schutzschalter für Quellen, die plötzlich viel weniger Angebote liefern | in Betrieb |
| Redaktion | Prüfliste, Feldsperren, Zusammenführen, Grenzfälle, Rückmeldungen | in Betrieb |
| Register | PostgreSQL, Datenmodell angelehnt an Open Referral HSDS | in Betrieb (lokal SQLite) |
| Website | Facettensuche, Suche in Alltagssprache, Wegweiser mit vier Fragen, Detailseiten, anonymes Feedback | in Betrieb (lokal) |
| Betrieb | Docker Compose hinter Traefik auf eigenem Server | geplant |

### Datenmodell

Das Modell folgt den Begriffen von Open Referral HSDS, ohne alle Tabellen zu übernehmen. Anbieter entsprechen den HSDS-Organisationen, Angebote den Services, und Termine halten die konkreten Daten von Kursen und Veranstaltungen. Ein Angebot kann mit mehreren Quellen verknüpft sein; bei Widersprüchen hat die Seite des Anbieters Vorrang. Das Feld `targets_parents` markiert Angebote für Eltern. Jeder Abruf wird mit Hash, Tokenverbrauch, Kosten und allfälligen Grenzen protokolliert.

### Themen-Konfiguration

Bereiche, Aufnahmeregel, Wegweiser-Fragen und Prompts liegen in Konfigurationsdateien unter `config/purpose/bildung/`. Region und Kanton sind Datenfelder oder Einstellungen, nie Teil von Namen im Code. Derselbe Kern könnte später ein anderes Thema bedienen, ohne dass die Pipeline geändert werden muss.

### Hintergrunddienst

Ein schlanker Python-Dienst läuft einmal täglich in der Zeitzone Europe/Zurich: fällige Quellen abholen, abgelaufene Termine und Dauerangebote prüfen, Links prüfen. Eine Dateisperre verhindert überlappende Läufe. Jede Aufgabe läuft für sich, ein Budgetstopp beim Abholen blockiert also die Ablaufprüfung nicht. Ein grösserer Orchestrator wie Prefect ist als spätere Option vorgemerkt.
