# Design decisions

[Deutsche Fassung](#deutsche-fassung)

The most important decisions, each with its rationale.

1. **Python backend with a separate Next.js frontend.** Python has the strongest ecosystem for fetching, Playwright and language models; Next.js handles faceted filters, the guide and later embeddable widgets well. A pure Python full-stack app would have been leaner but weaker for interactive filters.
2. **Pipeline first, website second.** The core task is correct data. The website was only built once collection, quality checks and editorial review were in place.
3. **Own schema based on Open Referral HSDS.** The full HSDS table set fits dated events and fetch provenance poorly. A lean four-level schema (legal entities → providers → sources → offerings and dates) keeps queries simple; an HSDS export can be derived later.
4. **One interface for all collection methods.** Every method takes a source and returns a fetch result. New methods and adapters can be added without touching the runner.
5. **Fixed adapters before language models.** Where many providers use the same template, a deterministic adapter costs nothing per run and does not hallucinate.
6. **Hash before every model call.** Most pages do not change from one day to the next. A content hash and item hashes keep the running cost close to zero.
7. **Language model with a strict schema, on cleaned text only.** This reduces tokens and makes the output testable.
8. **Legal guard before every request, strict on AI crawler rules.** A block that only targets AI crawlers is respected. As long as only a handful of sources are affected, they are contacted or maintained by hand; exceptions would be reconsidered only if essential sources were missing.
9. **A person approves new offerings.** The pipeline proposes, the editors decide. Manual corrections are locked against later runs.
10. **Circuit breaker for collapsing sources.** A sudden drop in offerings marks the source as disturbed; the published offerings stay online until the editors decide.
11. **Topic configuration separate from the core.** Domains, inclusion rule, school levels, guide and prompts are configuration files. Region is data, never part of code names.
12. **A lightweight worker is enough for the pilot.** For a pilot with around a hundred actively collected sources, a daily Python worker with a file lock is enough. Prefect is noted as a later option.
13. **Isolated second prompt against prompt bleed.** Measurements showed that assessing "clear cases" inside the same prompt distorted the inclusion recommendation. Separating it into a second call on plain facts eliminated the bleed. Later, the extra call was switched off in favour of the deterministic traffic light (green, yellow, red): no model call once rules suffice.
14. **Evidence check against hallucinations, and no calculated dates.** Code verifies age figures against the cleaned page text, translates school levels deterministically and discards plain headings. Recurring dates are never calculated from schedule rules because local school holidays and closures vary and computed dates look as authoritative as confirmed ones.
15. **Deterministic sitemap prefilter before the language model.** Large multi-page sources list hundreds of URLs while their overview pages show only a fraction. Filtering sitemaps with deterministic URL, CSS-class, keyword and date rules cuts cost and noise before any model runs.
16. **Containerised server operation with GitHub builds, rollback and R2 backup.** Six Docker Compose containers run behind Traefik on a dedicated Linux server, password-protected during editorial setup. GitHub Actions builds and tests images and deploys them with a pre-deploy backup, migration, health check and automatic rollback; nightly encrypted `restic` backups go to Cloudflare R2.

---

## Deutsche Fassung

Die wichtigsten Entscheide, je mit Begründung.

1. **Python-Backend mit getrenntem Next.js-Frontend.** Python hat das stärkste Umfeld für Abruf, Playwright und Sprachmodelle; Next.js eignet sich für Facettenfilter, den Wegweiser und spätere einbettbare Widgets. Eine reine Python-Anwendung wäre schlanker gewesen, aber schwächer bei interaktiven Filtern.
2. **Erst die Pipeline, dann die Website.** Die Kernaufgabe sind korrekte Daten. Die Website entstand erst, als Abholen, Qualitätsprüfung und Redaktion standen.
3. **Eigenes Schema angelehnt an Open Referral HSDS.** Der volle HSDS-Tabellensatz passt schlecht zu Einzelterminen und zur Herkunft aus Abrufen. Ein schlankes vierstufiges Schema (Rechtsträger → Anbieter → Quellen → Angebote und Termine) hält die Abfragen einfach; ein HSDS-Export lässt sich später ableiten.
4. **Eine Schnittstelle für alle Abholmethoden.** Jede Methode nimmt eine Quelle und liefert ein Abholergebnis. Neue Methoden und Adapter kommen dazu, ohne den Ablauf anzufassen.
5. **Feste Adapter vor Sprachmodellen.** Wo viele Anbieter dieselbe Vorlage nutzen, kostet ein fester Adapter pro Lauf nichts und erfindet nichts.
6. **Hash vor jedem Modellaufruf.** Die meisten Seiten ändern sich von einem Tag zum nächsten nicht. Inhalts- und Einzelhash halten die laufenden Kosten nahe null.
7. **Sprachmodell mit strengem Schema, nur auf bereinigtem Text.** Das spart Tokens und macht die Ausgabe prüfbar.
8. **Rechtsprüfung vor jedem Abruf, streng bei KI-Crawler-Regeln.** Auch eine Sperre nur für KI-Crawler wird befolgt. Solange nur wenige Quellen betroffen sind, werden sie angefragt oder von Hand gepflegt; Ausnahmen würden erst geprüft, wenn wesentliche Quellen fehlten.
9. **Ein Mensch gibt neue Angebote frei.** Die Pipeline schlägt vor, die Redaktion entscheidet. Korrekturen von Hand sind gegen spätere Läufe gesperrt.
10. **Schutzschalter für einbrechende Quellen.** Ein plötzlicher Rückgang markiert die Quelle als gestört; die veröffentlichten Angebote bleiben online, bis die Redaktion entscheidet.
11. **Themen-Konfiguration getrennt vom Kern.** Bereiche, Aufnahmeregel, Schulstufen, Wegweiser und Prompts sind Konfigurationsdateien. Die Region ist ein Datenfeld, nie Teil von Namen im Code.
12. **Für den Pilot reicht ein schlanker Dienst.** Für einen Pilot mit rund hundert aktiv abgeholten Quellen reicht ein täglicher Python-Dienst mit Dateisperre. Prefect ist als spätere Option vorgemerkt.
13. **Isolierter Zweit-Prompt gegen Abfärben.** Messungen zeigten, dass die Zusatzprüfung auf «klare Fälle» im selben Prompt die Aufnahme-Empfehlung verfälscht. Die Trennung in einen zweiten Aufruf auf reinen Fakten beseitigte das Abfärben. Später schalteten wir ihn zugunsten der festen Ampel (Grün, Gelb, Rot) ab: kein Modellaufruf, sobald Regeln reichen.
14. **Belegpflicht gegen Halluzinationen und keine berechneten Termine.** Fester Code prüft Alterszahlen gegen den bereinigten Seitentext, übersetzt Schulstufen deterministisch und verwirft blosse Überschriften. Wiederkehrende Termine werden nie aus Regeln berechnet, weil Ferien und Schliessungen je Anbieter variieren und berechnete Daten sonst genauso verbindlich wirken wie bestätigte.
15. **Deterministischer Sitemap-Vorfilter vor dem Sprachmodell.** Grosse Sammelquellen führen Hunderte Seiten, während die Startseite nur einen Bruchteil zeigt. Das Vorfiltern nach URL, CSS-Klassen, Schlüsselwörtern und Datum spart Kosten und reduziert Rauschen, bevor ein Modell läuft.
16. **Containerisierter Server-Betrieb mit GitHub-Builds, Rückfall und R2-Backup.** Sechs Docker-Compose-Container laufen hinter Traefik auf einem eigenen Linux-Server, während des Aufbaus passwortgeschützt. GitHub Actions baut und testet die Images und spielt sie mit vorheriger Sicherung, Migration, Gesundheitsprüfung und automatischem Rückfall aus; nächtliche verschlüsselte `restic`-Sicherungen gehen nach Cloudflare R2.
