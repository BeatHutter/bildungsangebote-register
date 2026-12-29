# Collection pipeline

[Deutsche Fassung](#deutsche-fassung)

## Method catalogue

Every source is assigned a collection method. All methods share one Python interface: a source goes in, a fetch result with log data and structured findings comes out.

| Code | Method | Language model | Status |
| --- | --- | --- | --- |
| M1 | Data delivery by agreement (export, feed) | no | planned |
| M2 | Machine-readable data (calendar files, structured data) | no | planned |
| M3 | Known software or page template, fixed adapter | no | in use (city CMS templates and two large event sources) |
| M4 | Simple HTTP fetch with detail pages, model reads the cleaned text | yes | in use |
| M5 | Browser fetch with Playwright for JavaScript pages | yes | in use |
| M6 | Documents (PDF, Word) via Apache Tika | yes | in use |
| M7 | Self-entry by providers | no | planned |
| M8 | Long-running offerings: fetched once as a draft, then watched by hash | once | in use |

The source analysis showed that a few large sources deliver most of the dated events, while more than half of the sources are long-running offerings that rarely change. Fixed adapters were therefore built first for the large sources, and M8 keeps the many quiet sources cheap.

## Sitemap prefilter and entry-page search

For large multi-page sources whose overview page only shows a fraction of their offerings, the pipeline reads the sitemap and applies deterministic prefilter rules (URL patterns, CSS classes, keywords, past dates) before a single page reaches a language model.

Separately, an AI-assisted entry-page search scans sitemaps and menus of a provider to suggest promising overview pages for editorial review. Linked third-party providers reported by the model while reading pages are verified against real links on the page and collected on a provider watchlist.

## Hash comparison

The cleaned main content of a page is hashed with SHA-256 before any call to a language model. If the hash is unchanged, the run stops there and costs no tokens. Individual offerings carry their own item hash, so a list page with one new course only processes that course. For documents the check has two stages: unchanged bytes skip text extraction, unchanged text skips the language model.

## Two-stage extraction and dates

The pipeline cleans HTML while preserving article headers and reading collapsible date popovers (`data-content`, `data-bs-content`). Beyond the overview page it fetches linked detail pages within the same website or subdomain up to a configurable limit. The language model receives cleaned text, never raw HTML, and its answer must match a strict Pydantic schema (with one repair attempt).

Separate `valid_from` and `valid_to` fields capture run periods of recurring offerings. Dates are only taken over when explicitly listed on the page; the language model is instructed not to calculate them from schedule rules such as "every Thursday outside school holidays". There is no check in code for this yet, so the editors verify the dates.

Personal email addresses and similar details are removed from the result before anything is stored; the fixed adapters remove them even earlier, while parsing. Descriptions are written by the model in original words and flagged as AI-generated.

## Evidence check and provider context

After extraction, fixed program code checks age figures against the cleaned page text and discards unsupported numbers. School levels (such as grades 1–3 or kindergarten) are translated deterministically from topic configuration. Plain headings like "Cost and registration" are dropped rather than stored as facts.

Before assessment, per-provider scope, exclusions, verification status and cleaning hints are scrubbed of personal data and passed to the model as context. Previously rejected offerings are stored in a rejection memory so they do not keep triggering cost and review effort.

## AI inclusion check and isolated second prompt

The model evaluates each offering against five configured inclusion questions, incorporating decided borderline cases as references, and outputs a recommendation (`include`, `unclear` or `exclude`) with reasoning per criterion.

An earlier extra check for "clear cases" was deliberately isolated in a separate second call receiving only prepared facts, after measurements showed that combining both questions in one prompt distorted the inclusion check. In operation it has since been switched off in favour of the deterministic traffic light (green, yellow, red) in the editorial interface: no extra model call once deterministic rules suffice.

## Budget and cost

Each call records tokens and estimated cost in Swiss francs. A configurable daily budget (default CHF 2) stops further calls once reached. The public everyday-language search has its own budget and falls back to a rule-based parser (also covering age groups and school levels without exact numbers).

## Fetch log, circuit breaker and field locks

Every run writes a fetch record: method, status, hash, tokens, cost, cookie consent and any limit hit. Sources with limits appear on a follow-up list for editorial review.

If an active source suddenly returns nothing or less than half of its usual number of offerings, existing published offerings remain untouched and the source is marked as disturbed. Manual corrections made by editors are locked against later runs; if the source later delivers a different value, it appears as a suggested change.

---

## Deutsche Fassung

### Methodenkatalog

Jede Quelle hat eine Abholmethode. Alle Methoden teilen eine Python-Schnittstelle: Hinein geht eine Quelle, heraus kommt ein Abholergebnis mit Protokolldaten und strukturierten Funden.

| Code | Methode | Sprachmodell | Stand |
| --- | --- | --- | --- |
| M1 | Datenlieferung nach Vereinbarung (Export, Feed) | nein | geplant |
| M2 | Maschinenlesbare Daten (Kalenderdateien, strukturierte Daten) | nein | geplant |
| M3 | Bekannte Software oder Seitenvorlage, fester Adapter | nein | in Betrieb (Vorlagen der Stadt und zwei grosse Terminquellen) |
| M4 | Einfacher HTTP-Abruf mit Detailseiten, Modell liest den bereinigten Text | ja | in Betrieb |
| M5 | Browserabruf mit Playwright für JavaScript-Seiten | ja | in Betrieb |
| M6 | Dokumente (PDF, Word) über Apache Tika | ja | in Betrieb |
| M7 | Selbsteintrag durch Anbieter | nein | geplant |
| M8 | Dauerangebote: einmal als Entwurf abholen, danach per Hash überwachen | einmal | in Betrieb |

Die Quellenanalyse hat gezeigt, dass wenige grosse Quellen die meisten Termine liefern und mehr als die Hälfte der Quellen Dauerangebote sind, die sich selten ändern. Deshalb entstanden zuerst feste Adapter für die grossen Quellen, und M8 hält die vielen ruhigen Quellen günstig.

### Sitemap-Vorfilter und Einstiegspunkt-Suche

Bei grossen Sammelquellen, deren Startseite nur einen Bruchteil der Angebote zeigt, liest die Pipeline die Sitemap und filtert Seiten mit festen Regeln (URL-Muster, CSS-Klassen, Schlüsselwörter, vergangene Daten) vorab aus, bevor eine Seite ans Sprachmodell geht.

Getrennt davon durchsucht eine KI-gestützte Einstiegspunkt-Suche Sitemaps und Menüs eines Anbieters und schlägt vielversprechende Übersichtsseiten für die Redaktion vor. Verlinkte Drittanbieter, die das Modell beim Lesen meldet, werden gegen echte Links der Seite geprüft und in einer Anbieter-Merkliste gesammelt.

### Hash-Vergleich

Der bereinigte Hauptinhalt einer Seite wird vor jedem Aufruf eines Sprachmodells mit SHA-256 gehasht. Ist der Hash unverändert, endet der Lauf dort und kostet keine Tokens. Einzelne Angebote tragen einen eigenen Hash, eine Listenseite mit einem neuen Kurs verarbeitet also nur diesen Kurs. Bei Dokumenten ist die Prüfung zweistufig: Unveränderte Bytes überspringen die Textextraktion, unveränderter Text überspringt das Sprachmodell.

### Zweistufige Extraktion und Termine

Beim Bereinigen von HTML bleiben Artikelköpfe erhalten, und aufklappbare Terminlisten (`data-content`, `data-bs-content`) werden ausgelesen. Über die Übersichtsseite hinaus lädt die Pipeline verlinkte Detailseiten derselben Website oder Subdomain bis zu einem einstellbaren Limit nach. Das Sprachmodell erhält nur bereinigten Text, nie rohes HTML; seine Antwort muss einem strengen Pydantic-Schema entsprechen (mit einem Reparaturversuch).

Getrennte Felder `valid_from` und `valid_to` erfassen Laufzeiten wiederkehrender Angebote. Termine werden nur übernommen, wenn sie ausdrücklich auf der Seite stehen; das Sprachmodell ist angewiesen, sie nicht aus Regeln wie «jeden Donnerstag ausser Schulferien» zu berechnen. Eine Prüfung im Code gibt es dafür noch nicht, die Redaktion kontrolliert die Termine.

Persönliche Mailadressen und ähnliche Angaben werden vor dem Speichern entfernt; die festen Adapter entfernen sie schon beim Auslesen. Beschreibungen schreibt das Modell in eigenen Worten, sie sind als KI-generiert markiert.

### Belegpflicht und Anbieter-Kontext

Nach der Extraktion prüft fester Programmcode Alterszahlen gegen den bereinigten Seitentext und verwirft unbelegte Werte. Schulstufen (wie «1.–3. Klasse» oder Kindergarten) übersetzt deterministische Logik aus der Themen-Konfiguration. Blosse Überschriften wie «Kosten und Anmeldung» werden aussortiert.

Vor der Bewertung gehen Aufnahmebereich, Ausschlüsse, Verifikationsstatus und Bereinigungshinweise pro Anbieter PII-bereinigt als Kontext ans Modell. Bereits abgelehnte Angebote speichert ein Ablehnungsgedächtnis, damit sie nicht wieder Kosten und Prüfaufwand auslösen.

### KI-Aufnahmeprüfung und isolierter Zweit-Prompt

Das Modell beurteilt jedes Angebot gegen fünf konfigurierte Aufnahmefragen, berücksichtigt entschiedene Grenzfälle als Vorlage und liefert eine Empfehlung (`include`, `unclear` oder `exclude`) mit Begründung pro Kriterium.

Eine frühere Zusatzprüfung auf «klare Fälle» lief bewusst getrennt in einem zweiten Aufruf auf reinen Angebotsfakten, nachdem Messungen zeigten, dass kombinierte Fragen im selben Prompt die Aufnahmeprüfung verfälschen. Im Betrieb ist sie seither zugunsten der festen Ampel (Grün, Gelb, Rot) abgeschaltet: kein zusätzlicher Modellaufruf, sobald feste Regeln genügen.

### Budget und Kosten

Jeder Aufruf hält Tokens und geschätzte Kosten in Franken fest. Ein einstellbares Tagesbudget (Standard 2 Franken) stoppt weitere Aufrufe, sobald es erreicht ist. Die öffentliche Suche in Alltagssprache hat ein eigenes Budget und weicht auf eine regelbasierte Auswertung aus (inklusive Alters- und Schulstufen ohne exakte Zahl).

### Abholprotokoll, Schutzschalter und Feldsperren

Jeder Lauf schreibt einen Protokolleintrag: Methode, Status, Hash, Tokens, Kosten, Cookie-Einwilligung und jede Grenze. Quellen mit Grenzen erscheinen auf einer Nachfassliste in der Redaktion.

Liefert eine aktive Quelle plötzlich nichts mehr oder weniger als die Hälfte ihrer üblichen Angebote, bleiben die veröffentlichten Angebote unangetastet und die Quelle wird als gestört markiert. Handkorrekturen der Redaktion sind gegen spätere Läufe gesperrt; liefert die Quelle später einen anderen Wert, erscheint er als Änderungsvorschlag.
