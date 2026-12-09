# Collection pipeline

[Deutsche Fassung](#deutsche-fassung)

## Method catalogue

Every source is assigned a collection method. All methods share one Python interface: a source goes in, a fetch result with log data and structured findings comes out.

| Code | Method | Language model | Status |
| --- | --- | --- | --- |
| M1 | Data delivery by agreement (export, feed) | no | planned |
| M2 | Machine-readable data (calendar files, structured data) | no | planned |
| M3 | Known software or page template, fixed adapter | no | in use (city CMS templates and two large event sources) |
| M4 | Simple HTTP fetch, model reads the cleaned text | yes | in use |
| M5 | Browser fetch with Playwright for JavaScript pages | yes | in use |
| M6 | Documents (PDF, Word) via Apache Tika | yes | in use |
| M7 | Self-entry by providers | no | planned |
| M8 | Long-running offerings: fetched once as a draft, then watched by hash | once | in use |

The source analysis showed that a few large sources deliver most of the dated events, while more than half of the sources are long-running offerings that rarely change. Fixed adapters were therefore built first for the large sources, and M8 keeps the many quiet sources cheap.

## Hash comparison

The cleaned main content of a page is hashed with SHA-256 before any call to a language model. If the hash is unchanged, the run stops there and costs no tokens. Individual offerings carry their own item hash, so a list page with one new course only processes that course. For documents the check has two stages: unchanged bytes skip text extraction, unchanged text skips the language model.

## Extraction

The language model only receives cleaned text, never raw HTML. Its answer must match a strict Pydantic schema; if it does not, there is one repair attempt. Personal email addresses and similar details are removed from the result before anything is stored; the fixed adapters remove them even earlier, while parsing. Descriptions are written by the model in original words and flagged as AI-generated.

## Budget and cost

Each call records tokens and cost in Swiss francs. A configurable daily budget (default CHF 2) stops all further calls once it is reached. The public everyday-language search has its own budget and falls back to a rule-based parser.

## Fetch log and follow-up list

Every run writes a fetch record: method, status, hash, tokens, cost, cookie consent and any limit hit. A blocked robots.txt, a server error or an unexpected page all end up there. Sources with limits appear on a follow-up list in the editorial interface, where a person decides whether to contact the provider or maintain the offering by hand.

## Circuit breaker

If an active source suddenly returns nothing or less than half of its usual number of offerings, the existing published offerings stay untouched. The source is marked as disturbed and goes to the editors. A redesign of a provider's website therefore does not silently delete offerings.

## Field locks

When the editors correct a field by hand, it is locked for that offering. Later runs do not overwrite it. If the source later delivers a different value, it appears as a suggested change next to the locked value, and the editors decide.

---

## Deutsche Fassung

### Methodenkatalog

Jede Quelle hat eine Abholmethode. Alle Methoden teilen eine Python-Schnittstelle: Hinein geht eine Quelle, heraus kommt ein Abholergebnis mit Protokolldaten und strukturierten Funden.

| Code | Methode | Sprachmodell | Stand |
| --- | --- | --- | --- |
| M1 | Datenlieferung nach Vereinbarung (Export, Feed) | nein | geplant |
| M2 | Maschinenlesbare Daten (Kalenderdateien, strukturierte Daten) | nein | geplant |
| M3 | Bekannte Software oder Seitenvorlage, fester Adapter | nein | in Betrieb (Vorlagen der Stadt und zwei grosse Terminquellen) |
| M4 | Einfacher HTTP-Abruf, Modell liest den bereinigten Text | ja | in Betrieb |
| M5 | Browserabruf mit Playwright für JavaScript-Seiten | ja | in Betrieb |
| M6 | Dokumente (PDF, Word) über Apache Tika | ja | in Betrieb |
| M7 | Selbsteintrag durch Anbieter | nein | geplant |
| M8 | Dauerangebote: einmal als Entwurf abholen, danach per Hash überwachen | einmal | in Betrieb |

Die Quellenanalyse hat gezeigt, dass wenige grosse Quellen die meisten Termine liefern und mehr als die Hälfte der Quellen Dauerangebote sind, die sich selten ändern. Deshalb entstanden zuerst feste Adapter für die grossen Quellen, und M8 hält die vielen ruhigen Quellen günstig.

### Hash-Vergleich

Der bereinigte Hauptinhalt einer Seite wird vor jedem Aufruf eines Sprachmodells mit SHA-256 gehasht. Ist der Hash unverändert, endet der Lauf dort und kostet keine Tokens. Einzelne Angebote tragen einen eigenen Hash, eine Listenseite mit einem neuen Kurs verarbeitet also nur diesen Kurs. Bei Dokumenten ist die Prüfung zweistufig: Unveränderte Bytes überspringen die Textextraktion, unveränderter Text überspringt das Sprachmodell.

### Extraktion

Das Sprachmodell erhält nur bereinigten Text, nie rohes HTML. Seine Antwort muss einem strengen Pydantic-Schema entsprechen, sonst folgt ein Reparaturversuch. Persönliche Mailadressen und ähnliche Angaben werden aus dem Ergebnis entfernt, bevor etwas gespeichert wird; die festen Adapter entfernen sie schon beim Auslesen. Beschreibungen schreibt das Modell in eigenen Worten, sie sind als KI-generiert markiert.

### Budget und Kosten

Jeder Aufruf hält Tokens und Kosten in Franken fest. Ein einstellbares Tagesbudget (Standard 2 Franken) stoppt alle weiteren Aufrufe, sobald es erreicht ist. Die öffentliche Suche in Alltagssprache hat ein eigenes Budget und weicht auf eine regelbasierte Auswertung aus.

### Abholprotokoll und Nachfassliste

Jeder Lauf schreibt einen Protokolleintrag: Methode, Status, Hash, Tokens, Kosten, Cookie-Einwilligung und jede Grenze. Eine gesperrte robots.txt, ein Serverfehler oder eine unerwartete Seite landen dort. Quellen mit Grenzen erscheinen auf einer Nachfassliste in der Redaktion. Dort entscheidet ein Mensch, ob der Anbieter angefragt oder das Angebot von Hand gepflegt wird.

### Schutzschalter

Liefert eine aktive Quelle plötzlich nichts mehr oder weniger als die Hälfte ihrer üblichen Angebote, bleiben die veröffentlichten Angebote unangetastet. Die Quelle wird als gestört markiert und geht an die Redaktion. Ein Umbau der Website eines Anbieters löscht so keine Angebote unbemerkt.

### Feldsperren

Korrigiert die Redaktion ein Feld von Hand, wird es für dieses Angebot gesperrt. Spätere Läufe überschreiben es nicht. Liefert die Quelle später einen anderen Wert, erscheint er als Änderungsvorschlag neben dem gesperrten Wert, und die Redaktion entscheidet.
