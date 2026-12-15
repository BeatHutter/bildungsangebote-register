import copy

from register.content import (
    clean_html,
    compute_content_hash,
    compute_item_hash,
)
from register.pii import scrub_extracted_facts, scrub_text


def test_html_cleaner_strips_boilerplate_and_produces_stable_hashes():
    html_v1 = """
    <!doctype html>
    <html lang="de">
      <head>
        <title>  Lernangebot   Oerlikon  </title>
        <style>.hidden { display: none; }</style>
        <script>console.log("analytics v1");</script>
      </head>
      <body>
        <header>
          <a href="/login">Login</a>
          <nav><a href="/impressum">Impressum</a></nav>
        </header>
        <!-- Kommentar soll entfernt werden -->
        <main>
          <h1>Hausaufgabenhilfe Oerlikon</h1>
          <p>Offenes Angebot für <strong>Primarschüler</strong> jeden Dienstag.</p>
          <p>
            <a href="/kurse/detail/1">Mehr erfahren</a>
            <a href="/kurse/detail/1#info">Anker-Duplikat</a>
            <a href="https://extern.example/anmeldung">Extern</a>
            <a href="#oben">Nach oben</a>
            <a href="mailto:info@verein.ch">Mail</a>
            <a href="tel:0444121111">Telefon</a>
            <a href="javascript:void(0)">JS</a>
          </p>
          <svg><title>Icon</title><path d="M0 0"/></svg>
          <noscript>Bitte JS aktivieren</noscript>
          <iframe src="https://tracker.example/embed"></iframe>
        </main>
        <footer>Copyright 2026 Alt</footer>
      </body>
    </html>
    """

    html_v2_same_content = """
    <!doctype html>
    <html lang="de">
      <head>
        <title>Lernangebot Oerlikon</title>
        <style>body { color: black; }</style>
        <script>console.log("analytics v2 changed token 9999");</script>
      </head>
      <body>
        <header><nav>Neues Menü</nav></header>
        <main>
          <h1>Hausaufgabenhilfe Oerlikon</h1>
          <p>Offenes Angebot für <strong>Primarschüler</strong> jeden Dienstag.</p>
          <p>
            <a href="/kurse/detail/1">Mehr erfahren</a>
            <a href="/kurse/detail/1#info">Anker-Duplikat</a>
            <a href="https://extern.example/anmeldung">Extern</a>
            <a href="#oben">Nach oben</a>
            <a href="mailto:info@verein.ch">Mail</a>
            <a href="tel:0444121111">Telefon</a>
            <a href="javascript:void(0)">JS</a>
          </p>
        </main>
        <footer>Copyright 2027 Neu</footer>
      </body>
    </html>
    """

    html_v3_changed_main = html_v1.replace("jeden Dienstag", "jeden Mittwoch")

    page1 = clean_html(html_v1, base_url="https://stadt-zuerich.example/bildung/index.html")
    page2 = clean_html(
        html_v2_same_content, base_url="https://stadt-zuerich.example/bildung/index.html"
    )
    page3 = clean_html(
        html_v3_changed_main, base_url="https://stadt-zuerich.example/bildung/index.html"
    )

    assert page1.title == "Lernangebot Oerlikon"
    assert "Hausaufgabenhilfe Oerlikon" in page1.cleaned_text
    assert "Offenes Angebot für Primarschüler jeden Dienstag." in page1.cleaned_text
    for forbidden in (
        "analytics",
        "display: none",
        "Impressum",
        "Copyright",
        "Kommentar",
        "Bitte JS aktivieren",
        "Login",
    ):
        assert forbidden not in page1.cleaned_text

    assert page1.links == [
        "https://stadt-zuerich.example/kurse/detail/1",
        "https://extern.example/anmeldung",
    ]
    assert page1.content_hash == page2.content_hash
    assert page1.content_hash != page3.content_hash
    assert page1.content_hash == compute_content_hash(page1.cleaned_text)

    # Truncation happens AFTER computing content_hash over full cleaned text.
    truncated = clean_html(
        html_v1,
        base_url="https://stadt-zuerich.example/bildung/index.html",
        max_chars=25,
    )
    assert len(truncated.cleaned_text) == 25
    assert truncated.content_hash == page1.content_hash

    # Title falls back to first <h1> when <title> is missing.
    fallback_page = clean_html(
        "<html><body><article><h1>Bibliothekskurs</h1><p>Gratis</p></article></body></html>",
        base_url="https://pbz.example/",
    )
    assert fallback_page.title == "Bibliothekskurs"

    # compute_item_hash is independent of dict key insertion order (including nested dicts).
    facts_a = {"title": "Lesetreff", "meta": {"age_min": 6, "age_max": 12}, "free": True}
    facts_b = {"free": True, "meta": {"age_max": 12, "age_min": 6}, "title": "Lesetreff"}
    assert compute_item_hash(facts_a) == compute_item_hash(facts_b)


def test_pii_scrubber_strips_personal_contacts_and_raw_prose():
    raw = (
        "Lernclub für Jugendliche in Zürich.\n"
        "Kontaktperson: Anna Beispiel\n"
        "Kursleitung: Max Muster\n"
        "Leitung: Dr. Petra Test\n"
        "Ansprechperson: Kim Privat\n"
        "Privat: hans.muster@verein.ch\n"
        "Mobil: +41 79 123 45 67 oder +41 (0) 77 222-33-44 oder 076 555 44 33 oder 0041 78 999 88 77\n"
        "Allgemein: info@verein.ch und beratung@stadt-zuerich.ch\n"
        "Telefon: 044 412 11 11, +41 44 412 22 22, 043 111 22 33, 058 222 33 44, "
        "Gratisnummer 0800 111 222, Infoline 0848 123 456, Jugendtelefon 147, Dargebotene Hand 143"
    )

    cleaned = scrub_text(raw)

    for removed in (
        "hans.muster@verein.ch",
        "+41 79 123 45 67",
        "+41 (0) 77 222-33-44",
        "076 555 44 33",
        "0041 78 999 88 77",
        "Anna Beispiel",
        "Max Muster",
        "Petra Test",
        "Kim Privat",
        "Kontaktperson:",
        "Kursleitung:",
    ):
        assert removed not in cleaned

    for kept in (
        "info@verein.ch",
        "beratung@stadt-zuerich.ch",
        "044 412 11 11",
        "+41 44 412 22 22",
        "043 111 22 33",
        "058 222 33 44",
        "0800 111 222",
        "0848 123 456",
        "147",
        "143",
    ):
        assert kept in cleaned

    original_facts = {
        "title": "Lernclub",
        "contact": "Kontaktperson: Anna Beispiel\nE-Mail: hans.muster@verein.ch / info@verein.ch",
        "raw_summary_hint": "Kopierter Originalabsatz der Quellseite darf nie gespeichert werden.",
        "raw_html": "<p>Original HTML</p>",
        "raw_text": "Original Volltext",
        "notes": [
            "Mobil +41 79 123 45 67",
            {"phone": "044 412 11 11", "raw_summary_hint": "nested prose"},
        ],
    }
    snapshot = copy.deepcopy(original_facts)

    scrubbed = scrub_extracted_facts(original_facts)

    # Input dict must not be mutated.
    assert original_facts == snapshot

    # Raw third-party prose/html/text keys are stripped completely.
    assert "raw_summary_hint" not in scrubbed
    assert "raw_html" not in scrubbed
    assert "raw_text" not in scrubbed
    assert "raw_summary_hint" not in scrubbed["notes"][1]

    # Personal PII removed, functional contacts preserved inside nested structures.
    assert "Anna Beispiel" not in scrubbed["contact"]
    assert "hans.muster@verein.ch" not in scrubbed["contact"]
    assert "info@verein.ch" in scrubbed["contact"]
    assert "+41 79 123 45 67" not in scrubbed["notes"][0]
    assert scrubbed["notes"][1]["phone"] == "044 412 11 11"
