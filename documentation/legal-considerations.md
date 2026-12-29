# Legal considerations

[Deutsche Fassung](#deutsche-fassung)

This page describes how the project handles the legal questions of collecting public web content. It is not legal advice. A short legal review is planned before the public website goes live.

## robots.txt

- robots.txt is checked before every request, for every page and document.
- A general block, or a block for the project's own crawler, stops the request.
- A block that names AI crawlers only (for example GPTBot or ClaudeBot) is respected as well, because the pipeline uses a language model. The source is marked and goes on the follow-up list.
- If a site has no robots.txt (HTTP 404), this counts as no restriction, as defined in RFC 9309, and is logged. On server errors or timeouts the request is cancelled.
- Logins, captchas and bot checks are never bypassed.
- Cookie banners are accepted only when the public content does not appear otherwise; this is logged.

A recheck in December 2026 found three sources with AI crawler blocks among more than 400; none of them is in the first wave. The first full run then came across a block at one first-wave source and skipped it. Blocked sources are contacted or maintained by hand.

## Copyright

Facts such as title, date, location, price and target age are taken over. Descriptions are not copied: a language model writes a short description in its own words, flagged as AI-generated. Each offering links to the provider's page, so the register sends visitors to the provider.

## Personal data

The register contains no personal data. Personal email addresses and similar details are removed before anything is stored, and an offering that still contains personal data cannot be approved. The public website has no accounts, no cookies for tracking and no analytics. Feedback is anonymous.

## Language model providers

During internal, password-protected operation, low-cost models from interchangeable providers are used for extraction, which only processes public web content. Before the everyday-language search goes public, it will switch to a provider with processing in the EU or Switzerland and no data retention, and search queries will not be logged.

---

## Deutsche Fassung

Diese Seite beschreibt, wie das Projekt mit den rechtlichen Fragen beim Abholen öffentlicher Webinhalte umgeht. Sie ist keine Rechtsberatung. Vor dem Start der öffentlichen Website ist eine rechtliche Kurzprüfung vorgesehen.

### robots.txt

- Die robots.txt wird vor jedem Abruf geprüft, für jede Seite und jedes Dokument.
- Eine allgemeine Sperre oder eine Sperre für den eigenen Crawler stoppt den Abruf.
- Auch eine Sperre, die nur KI-Crawler nennt (etwa GPTBot oder ClaudeBot), wird befolgt, weil die Pipeline ein Sprachmodell nutzt. Die Quelle wird markiert und kommt auf die Nachfassliste.
- Hat eine Website keine robots.txt (HTTP 404), gilt das nach RFC 9309 als keine Einschränkung und wird protokolliert. Bei Serverfehlern oder Zeitüberschreitung wird abgebrochen.
- Logins, Captchas und Bot-Prüfungen werden nie umgangen.
- Cookie-Banner werden nur akzeptiert, wenn der öffentliche Inhalt sonst nicht erscheint; das wird protokolliert.

Eine Nachprüfung im Dezember 2026 fand unter über 400 Quellen drei mit KI-Crawler-Sperre; keine davon gehört zur ersten Welle. Beim ersten vollständigen Lauf stiess die Pipeline bei einer Quelle der ersten Welle auf eine Sperre und liess sie aus. Gesperrte Quellen werden angefragt oder von Hand gepflegt.

### Urheberrecht

Übernommen werden Fakten wie Titel, Datum, Ort, Preis und Zielalter. Beschreibungen werden nicht kopiert: Ein Sprachmodell schreibt eine Kurzbeschreibung in eigenen Worten, markiert als KI-generiert. Jedes Angebot verlinkt auf die Seite des Anbieters, das Register schickt die Besucher also dorthin.

### Personendaten

Das Register enthält keine Personendaten. Persönliche Mailadressen und ähnliche Angaben werden entfernt, bevor etwas gespeichert wird, und ein Angebot, das noch Personendaten enthält, lässt sich nicht freigeben. Die öffentliche Website hat keine Konten, keine Tracking-Cookies und keine Analysedienste. Rückmeldungen sind anonym.

### Anbieter der Sprachmodelle

Im internen, passwortgeschützten Betrieb werden für die Extraktion günstige Modelle austauschbarer Anbieter genutzt; dabei werden nur öffentliche Webinhalte verarbeitet. Bevor die Suche in Alltagssprache öffentlich wird, wechselt sie zu einem Anbieter mit Verarbeitung in der EU oder der Schweiz ohne Datenspeicherung, und Suchanfragen werden nicht protokolliert.
