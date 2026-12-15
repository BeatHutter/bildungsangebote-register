# Code excerpt

**English** · [Deutsch](#deutsch)

> **Work in progress.** Selected parts of the collection pipeline, taken from the private working repository. They run and are tested on their own, but this is not the complete application.

| File | What it shows |
| --- | --- |
| [`register/legal_guard.py`](register/legal_guard.py) | robots.txt check before every request, including rules that only block AI crawlers |
| [`register/http_client.py`](register/http_client.py) | Polite fetching: a delay per host, limited retries |
| [`register/content.py`](register/content.py) | Cleaning HTML and hashing it, so unchanged pages cost no tokens |
| [`register/llm_client.py`](register/llm_client.py) | Language model with a fixed output schema, one repair attempt and a daily budget |
| [`register/pii.py`](register/pii.py) | Removing personal data before anything is stored |
| [`register/quality.py`](register/quality.py) | Quality rules without a language model (shortened) |
| [`register/deduplication.py`](register/deduplication.py) | Duplicate suggestions with reasons (shortened) |
| [`config/`](config/) | Topic rules and extraction prompt, separate from the code (shortened) |

`register/models.py` replaces the database models of the full application. Some comments and the prompt are in German, the language of the sources. All test data is invented.

Run the tests with [uv](https://docs.astral.sh/uv/), from this folder:

```bash
uv run pytest
```

## Deutsch

> **Work in Progress.** Ausgewählte Teile der Abhol-Pipeline aus dem privaten Arbeitsrepository. Sie laufen für sich und sind getestet, sind aber nicht die vollständige Anwendung.

| Datei | Was sie zeigt |
| --- | --- |
| [`register/legal_guard.py`](register/legal_guard.py) | Prüfung der robots.txt vor jedem Abruf, auch bei Sperren nur für KI-Crawler |
| [`register/http_client.py`](register/http_client.py) | Rücksichtsvolles Abrufen: Wartezeit pro Website, begrenzte Wiederholungen |
| [`register/content.py`](register/content.py) | HTML bereinigen und hashen, damit unveränderte Seiten keine Tokens kosten |
| [`register/llm_client.py`](register/llm_client.py) | Sprachmodell mit festem Ausgabeschema, einem Reparaturversuch und Tagesbudget |
| [`register/pii.py`](register/pii.py) | Personendaten entfernen, bevor etwas gespeichert wird |
| [`register/quality.py`](register/quality.py) | Prüfregeln ohne Sprachmodell (gekürzt) |
| [`register/deduplication.py`](register/deduplication.py) | Dublettenvorschläge mit Begründung (gekürzt) |
| [`config/`](config/) | Themenregeln und Extraktions-Prompt, getrennt vom Code (gekürzt) |

`register/models.py` ersetzt die Datenbankmodelle der vollständigen Anwendung. Alle Testdaten sind erfunden. Tests starten: `uv run pytest` in diesem Ordner.
