# Design decisions

[Deutsche Fassung](#deutsche-fassung)

The most important decisions, each with its rationale.

1. **Python backend with a separate Next.js frontend.** Python has the strongest ecosystem for fetching, Playwright and language models; Next.js handles faceted filters, the guide and later embeddable widgets well. A pure Python full-stack app would have been leaner but weaker for interactive filters.
2. **Pipeline first, website second.** The core task is correct data. The website was only built once collection, quality checks and editorial review were in place.
3. **Own schema based on Open Referral HSDS.** The full HSDS table set fits dated events and fetch provenance poorly. A lean schema with the same concepts keeps queries simple; an HSDS export can be derived later.
4. **One interface for all collection methods.** Every method takes a source and returns a fetch result. New methods and adapters can be added without touching the runner.
5. **Fixed adapters before language models.** Where many providers use the same template, a deterministic adapter costs nothing per run and does not hallucinate.
6. **Hash before every model call.** Most pages do not change from one day to the next. A content hash and item hashes keep the running cost close to zero.
7. **Language model with a strict schema, on cleaned text only.** This reduces tokens and makes the output testable.
8. **Legal guard before every request, strict on AI crawler rules.** A block that only targets AI crawlers is respected. As long as only a handful of sources are affected, they are contacted or maintained by hand; exceptions would be reconsidered only if essential sources were missing.
9. **A person approves new offerings.** The pipeline proposes, the editors decide. Manual corrections are locked against later runs.
10. **Circuit breaker for collapsing sources.** A sudden drop in offerings marks the source as disturbed; the published offerings stay online until the editors decide.
11. **Topic configuration separate from the core.** Domains, inclusion rule, guide and prompts are configuration files. Region is data, never part of code names.
12. **A lightweight worker is enough for the pilot.** For a pilot with around a hundred actively collected sources, a daily Python worker with a file lock is enough. Prefect is noted as a later option.

---

## Deutsche Fassung

Die wichtigsten Entscheide, je mit Begründung.

1. **Python-Backend mit getrenntem Next.js-Frontend.** Python hat das stärkste Umfeld für Abruf, Playwright und Sprachmodelle; Next.js eignet sich für Facettenfilter, den Wegweiser und spätere einbettbare Widgets. Eine reine Python-Anwendung wäre schlanker gewesen, aber schwächer bei interaktiven Filtern.
2. **Erst die Pipeline, dann die Website.** Die Kernaufgabe sind korrekte Daten. Die Website entstand erst, als Abholen, Qualitätsprüfung und Redaktion standen.
3. **Eigenes Schema angelehnt an Open Referral HSDS.** Der volle HSDS-Tabellensatz passt schlecht zu Einzelterminen und zur Herkunft aus Abrufen. Ein schlankes Schema mit denselben Begriffen hält die Abfragen einfach; ein HSDS-Export lässt sich später ableiten.
4. **Eine Schnittstelle für alle Abholmethoden.** Jede Methode nimmt eine Quelle und liefert ein Abholergebnis. Neue Methoden und Adapter kommen dazu, ohne den Ablauf anzufassen.
5. **Feste Adapter vor Sprachmodellen.** Wo viele Anbieter dieselbe Vorlage nutzen, kostet ein fester Adapter pro Lauf nichts und erfindet nichts.
6. **Hash vor jedem Modellaufruf.** Die meisten Seiten ändern sich von einem Tag zum nächsten nicht. Inhalts- und Einzelhash halten die laufenden Kosten nahe null.
7. **Sprachmodell mit strengem Schema, nur auf bereinigtem Text.** Das spart Tokens und macht die Ausgabe prüfbar.
8. **Rechtsprüfung vor jedem Abruf, streng bei KI-Crawler-Regeln.** Auch eine Sperre nur für KI-Crawler wird befolgt. Solange nur wenige Quellen betroffen sind, werden sie angefragt oder von Hand gepflegt; Ausnahmen würden erst geprüft, wenn wesentliche Quellen fehlten.
9. **Ein Mensch gibt neue Angebote frei.** Die Pipeline schlägt vor, die Redaktion entscheidet. Korrekturen von Hand sind gegen spätere Läufe gesperrt.
10. **Schutzschalter für einbrechende Quellen.** Ein plötzlicher Rückgang markiert die Quelle als gestört; die veröffentlichten Angebote bleiben online, bis die Redaktion entscheidet.
11. **Themen-Konfiguration getrennt vom Kern.** Bereiche, Aufnahmeregel, Wegweiser und Prompts sind Konfigurationsdateien. Die Region ist ein Datenfeld, nie Teil von Namen im Code.
12. **Für den Pilot reicht ein schlanker Dienst.** Für einen Pilot mit rund hundert aktiv abgeholten Quellen reicht ein täglicher Python-Dienst mit Dateisperre. Prefect ist als spätere Option vorgemerkt.
