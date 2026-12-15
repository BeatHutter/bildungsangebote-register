# Education Offerings Register

**English** · [Deutsch](README.de.md)

A register of public and non-profit education offerings for children, young people and families. A pipeline collects the offerings from the providers' websites on a regular schedule, a language model puts them into a fixed structure, and an editorial team approves them. Parents and young people then find them through a search in everyday language. The pilot area is the city of Zurich, later the whole canton.

> **Work in progress (15 Dec 2026).** The pipeline, the editorial interface and the website are built and run locally; the first wave of real sources has been collected. Operation on a dedicated server and the public website for families come next. This repository contains the documentation, the project page and a [code excerpt](code/) that runs on its own.

Project page: <https://bildungsangebote.bh-automation.cloud/en/>

## Screenshots

| Website: search in everyday language | Editorial interface: review list with reasons |
| --- | --- |
| [![Website with recognised filters and matching offerings](docs/assets/website.webp)](docs/assets/website.webp) | [![Editorial interface with offerings to review](docs/assets/redaktion.webp)](docs/assets/redaktion.webp) |

The interface is in German. The screenshots show invented sample data.

## Background

Zurich has hundreds of offerings for children and young people: tutoring and homework help, career choice, music and crafts, sport, counselling, courses for parents. They come from the city and the canton, community centres, libraries, clubs and foundations. Each provider publishes on its own website in its own format, often as a PDF or inside a course booking system. There is no overview of all of them. Anyone looking for something for their child has to know where to look.

For the pilot, more than 400 sources were reviewed and each was assigned a collection method. Many sites share the same templates, others need a browser, and some only publish documents. Some change rarely and are easier to maintain by hand.

## What it does

- **Collects offerings economically.** Common page templates have fixed adapters that need no language model at all. For the remaining pages a language model reads the cleaned text. A hash comparison detects unchanged pages, which cost no tokens. A daily budget is a hard stop on spending.
- **Reads JavaScript pages and documents.** Pages that are built in the browser are fetched with Playwright. PDF and Word programmes are read with Apache Tika.
- **Checks the rules before every request.** robots.txt applies, including rules that only block AI crawlers. A blocked source is not fetched at all and goes on a follow-up list.
- **Checks quality and duplicates.** Missing information on cost, access or location is flagged. The same offering found in several sources is detected and merged, with the provider's own page taking precedence.
- **Editorial approval.** No new offering is published without human approval. Anything the editors correct by hand stays locked: the pipeline does not overwrite it and reports new values as a suggestion. Borderline cases for the inclusion rule are collected with their rationale.
- **Search in everyday language.** A query such as "free football for 10-year-olds in Oerlikon" is translated into filters. If the language model is unavailable or the budget is used up, a rule-based parser takes over. Faceted filters and a four-question guide complement the search.

## How it works

```mermaid
flowchart LR
    Q[Sources<br/>websites, PDFs] --> G[Rules check<br/>robots.txt]
    G -->|blocked| N[Follow-up list]
    G -->|allowed| M[Method catalogue<br/>M3–M6, M8]
    M --> H{Content<br/>changed?}
    H -->|no| S[0 tokens]
    H -->|yes| E[Extraction<br/>adapter or<br/>LLM with schema]
    E --> V[Quality and<br/>duplicates]
    V --> R[Editorial<br/>approval]
    R --> D[(Register)]
    D --> W[Website<br/>search, guide]
```

1. **Source register:** Each source has a collection method, a wave and a frequency. The methods range from fixed adapters to HTTP and browser fetching to reading documents.
2. **Rules check:** Before every request a guard checks robots.txt. Every limit is recorded in the fetch log.
3. **Hash comparison:** A hash is stored per page and per offering. Only changed content goes further.
4. **Extraction:** Fixed adapters or a low-cost language model with a strict output schema. Personal email addresses and similar details are removed before anything is stored. The model writes short descriptions in its own words.
5. **Quality and editorial review:** Rules check required fields and age ranges, duplicates are suggested, the editors approve.
6. **Website:** Server-side rendered, without accounts and without tracking.

A background worker runs the collection, the expiry check and the link check every day.

## Status

| Metric | Value |
| --- | ---: |
| Sources reviewed in the source analysis | more than 400 |
| Domains (e.g. learning and tutoring, movement and sport) | 6 |
| Automated tests, backend | 491 |
| Automated tests, frontend | 88 |

**First wave with real sources (11 Dec 2026):** 57 of 58 sources were fetched. One was skipped because its robots.txt blocks AI crawlers. The run found 108 new offerings and cost CHF 1.52 in model usage. Of all offerings collected so far, 46 have been approved by hand. The review also showed where the inclusion rule is still unclear, for example for information events. Measurements of extraction quality will follow.

## Technology

| Area | Used |
| --- | --- |
| Backend and pipeline | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, httpx |
| Fetching | Playwright for JavaScript pages, Apache Tika for documents |
| Language models | low-cost models through an OpenAI-compatible interface, provider interchangeable |
| Addresses | Swisstopo GeoAdmin, mapped to district and quarter |
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS |
| Database | PostgreSQL, data model based on Open Referral HSDS; pgvector for semantic search planned |
| Operations | planned: Docker Compose behind Traefik on a dedicated server |

The core is separate from the topic configuration. Domains, inclusion rule, guide and prompts live in configuration files, so the same core can later serve other topics.

## Governance

The principles are described in more detail on the [project page](https://bildungsangebote.bh-automation.cloud/en/#principles):

- **robots.txt applies.** A block that only targets AI crawlers is respected too. Logins, captchas and bot checks are never bypassed.
- **Take the facts, write the text.** Title, date, location and price are taken over. Descriptions are written in original words and marked as AI-generated.
- **No personal data.** It is removed before anything is stored, and approval of an offering containing personal data is blocked.
- **A person approves.** The pipeline proposes, the editors decide.
- **AI only where needed.** Fixed adapters and hash comparison first, a daily budget as a hard limit.
- **No accounts, no tracking** on the public website.

## What is in this repository

| Path | Content |
| --- | --- |
| `README.md`, `README.de.md` | This overview in English and German |
| [`code/`](code/) | Excerpt from the pipeline, with tests: robots.txt check, hashing, language model with budget, personal data, quality rules, duplicates |
| [`documentation/architecture.md`](documentation/architecture.md) | Layers, data flow, components |
| [`documentation/pipeline.md`](documentation/pipeline.md) | Method catalogue, hash comparison, budget, fetch log |
| [`documentation/decisions.md`](documentation/decisions.md) | The key design decisions and their rationale |
| [`documentation/legal-considerations.md`](documentation/legal-considerations.md) | robots.txt, copyright, personal data |
| `docs/` | The project page (GitHub Pages), German and English |
| `CHANGELOG.md` | Changes to this repository |
| `SECURITY.md` | Reporting security issues |
| `LICENSE` | Licence |

The documents in `documentation/` contain an English and a German version in the same file.

The complete application, the source analysis, the collected offering data and internal working documents are not published.

## Licence

Code under the MIT licence, texts and images in this repository under CC BY 4.0. Details in [`LICENSE`](LICENSE).

## Contact

Beat Hutter · [LinkedIn](https://www.linkedin.com/in/beat-hutter-2687414b/) · [Project page](https://bildungsangebote.bh-automation.cloud/en/)
