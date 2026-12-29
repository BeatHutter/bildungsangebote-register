# Architecture

[Deutsche Fassung](#deutsche-fassung)

## Overview

The system has three parts: a collection pipeline, an editorial interface and a public website. All three share one PostgreSQL database on a dedicated Linux server. A background worker for daily runs is built; while the register is being built up, runs are still started by hand.

```mermaid
flowchart TB
    subgraph Pipeline
        SR[Source register &amp;<br/>entry-page search] --> LG[Legal guard<br/>robots.txt]
        LG --> PF[Sitemap prefilter<br/>no AI]
        PF --> MC[Method catalogue<br/>M3–M6, M8]
        MC --> HC[Hash check]
        HC --> EX[Two-stage extraction<br/>evidence check &amp; context]
        EX --> QV[AI inclusion check,<br/>rejection memory &amp; rules]
    end
    QV --> DB[(PostgreSQL)]
    DB <--> RV[Editorial interface<br/>/review]
    DB --> API[Public API]
    API --> WEB[Website<br/>Next.js, SSR, brand package]
    WK[Background worker<br/>daily] --> SR
```

## Layers

| Layer | Content | Status |
| --- | --- | --- |
| Sources | Websites, course booking systems, PDF programmes of over 400 providers; AI-assisted entry-page search | in use |
| Legal guard | robots.txt including AI crawler rules, cookie banners only when content is hidden | in use |
| Prefilter | Deterministic sitemap prefilter before calling any language model | in use |
| Method catalogue | fixed adapters, HTTP with detail pages, browser fetching, document reading, watcher for rarely changing offerings | in use (M3–M6, M8); M1, M2, M7 planned |
| Extraction | fixed adapters or LLM with Pydantic schema, article headers and date popovers, evidence check, personal data removed before storage | in use |
| Enrichment &amp; context | short description in original words, scrubbed provider context, domain assignment, geocoding via Swisstopo | in use |
| Quality &amp; inclusion | AI inclusion check with reference cases, rejection memory, deterministic rules, duplicate detection, circuit breaker | in use |
| Editorial | review queue with traffic lights, field locks, provider cards, decision register, persistent review notes, borderline cases, feedback | in use |
| Register | PostgreSQL, four-level data model based on Open Referral HSDS | in use (pgvector planned) |
| Website | replaceable brand package, faceted search, everyday-language search, four-question guide, detail pages, anonymous feedback | in use (password-protected) |
| Operations | Docker Compose (6 containers) behind Traefik on a dedicated Linux server, GitHub Actions/GHCR with rollback, nightly encrypted restic backup to Cloudflare R2 | in use (not yet public) |

## Data model

The model follows the concepts of Open Referral HSDS across four levels without copying all HSDS tables: legal entities → providers (HSDS organisations) → sources → offerings (HSDS services) and occurrences (concrete dates). Separate `valid_from` and `valid_to` fields capture run periods of recurring offerings without deriving dates from rules. An offering can be linked to several sources; the provider's own page takes precedence when they disagree. Each fetch is logged with hash, token usage, cost and any limit encountered.

## Topic configuration

Domains, inclusion rule, school levels, guide questions and prompts live in configuration files under `config/purpose/bildung/`. Region and canton are data fields or settings, never part of names in the code. The same core could later serve another topic without code changes in the pipeline.

## Background worker and deployment

A lightweight Python worker is designed to run once a day in the Europe/Zurich time zone (not switched on yet): collect due sources, check expired dates and long-running offerings, check links. A file lock prevents overlapping runs. Each job runs in isolation, so a budget stop in collection does not block the expiry check.

The production stack runs as six Docker Compose containers behind Traefik (frontend, backend, worker, PostgreSQL, Apache Tika, backup). GitHub Actions builds and tests images, publishes them to GHCR and deploys via SSH with a pre-deploy backup, database migration, health check and automatic rollback on failure. Nightly encrypted `restic` backups go to Cloudflare R2.

---

## Deutsche Fassung

### Überblick

Das System hat drei Teile: eine Abhol-Pipeline, eine Redaktionsoberfläche und eine öffentliche Website. Alle drei teilen sich eine PostgreSQL-Datenbank auf einem eigenen Linux-Server. Ein Hintergrunddienst für den täglichen Betrieb ist gebaut, während des Aufbaus werden die Läufe noch von Hand gestartet.

### Schichten

| Schicht | Inhalt | Stand |
| --- | --- | --- |
| Quellen | Websites, Kurssoftware, PDF-Programme von über 400 Anbietern; KI-gestützte Einstiegspunkt-Suche | in Betrieb |
| Rechtsprüfung | robots.txt inklusive KI-Crawler-Regeln, Cookie-Banner nur, wenn der Inhalt sonst verborgen bleibt | in Betrieb |
| Vorfilter | Deterministischer Sitemap-Vorfilter vor jedem Sprachmodell-Aufruf | in Betrieb |
| Methodenkatalog | feste Adapter, HTTP mit Detailseiten, Browserabruf, Dokumente lesen, Wächter für selten ändernde Angebote | in Betrieb (M3–M6, M8); M1, M2, M7 geplant |
| Extraktion | feste Adapter oder Sprachmodell mit Pydantic-Schema, Artikelkopf und Termin-Popovers, Belegpflicht, Personendaten vor dem Speichern entfernt | in Betrieb |
| Anreicherung &amp; Kontext | Kurzbeschreibung in eigenen Worten, bereinigter Anbieter-Kontext, Zuordnung zum Bereich, Adressen über Swisstopo | in Betrieb |
| Qualität &amp; Prüfung | KI-Aufnahmeprüfung mit Grenzfällen, Ablehnungsgedächtnis, feste Regeln, Dublettenerkennung, Schutzschalter | in Betrieb |
| Redaktion | Prüfliste mit Ampeln, Feldsperren, Anbieter-Karten, Entscheidungsregister, dauerhafte Prüfnotizen, Grenzfälle, Rückmeldungen | in Betrieb |
| Register | PostgreSQL, vierstufiges Datenmodell angelehnt an Open Referral HSDS | in Betrieb (pgvector geplant) |
| Website | austauschbares Brand-Paket, Facettensuche, Suche in Alltagssprache, Wegweiser mit vier Fragen, Detailseiten, anonymes Feedback | in Betrieb (passwortgeschützt) |
| Betrieb | Docker Compose (6 Container) hinter Traefik auf eigenem Linux-Server, GitHub Actions/GHCR mit Rückfall, nächtliches verschlüsseltes restic-Backup nach Cloudflare R2 | in Betrieb (noch nicht öffentlich) |

### Datenmodell

Das Modell folgt den Begriffen von Open Referral HSDS über vier Stufen, ohne alle HSDS-Tabellen zu übernehmen: Rechtsträger → Anbieter (HSDS-Organisationen) → Quellen → Angebote (HSDS-Services) und Termine (konkrete Daten). Getrennte Felder `valid_from` und `valid_to` erfassen Laufzeiten wiederkehrender Angebote, ohne Termine aus Regeln zu berechnen. Ein Angebot kann mit mehreren Quellen verknüpft sein; bei Widersprüchen hat die Seite des Anbieters Vorrang. Jeder Abruf wird mit Hash, Tokenverbrauch, Kosten und allfälligen Grenzen protokolliert.

### Themen-Konfiguration

Bereiche, Aufnahmeregel, Schulstufen, Wegweiser-Fragen und Prompts liegen in Konfigurationsdateien unter `config/purpose/bildung/`. Region und Kanton sind Datenfelder oder Einstellungen, nie Teil von Namen im Code. Derselbe Kern könnte später ein anderes Thema bedienen, ohne dass die Pipeline geändert werden muss.

### Hintergrunddienst und Auslieferung

Ein schlanker Python-Dienst ist für einen Lauf pro Tag in der Zeitzone Europe/Zurich gebaut (noch nicht eingeschaltet): fällige Quellen abholen, abgelaufene Termine und Dauerangebote prüfen, Links prüfen. Eine Dateisperre verhindert überlappende Läufe. Jede Aufgabe läuft für sich, ein Budgetstopp beim Abholen blockiert also die Ablaufprüfung nicht.

Der Betrieb läuft als sechs Docker-Compose-Container hinter Traefik (Frontend, Backend, Worker, PostgreSQL, Apache Tika, Backup). GitHub Actions baut und testet Images, legt sie in GHCR ab und spielt sie per SSH aus – mit Sicherung davor, Datenbankmigration, Gesundheitsprüfung und automatischem Rückfall bei Fehlern. Nächtliche verschlüsselte `restic`-Sicherungen gehen nach Cloudflare R2.
