# Education Offerings Register

**English** · [Deutsch](README.de.md)

A central register and website for education offerings for children, young people and their parents. An AI reads the providers' websites and, combined with deterministic rules, fills a structured database. It can be searched with filters, through a guided search or in natural language. The pilot area is the city of Zurich, later the whole canton.

> **Work in progress (29 Dec 2026).** The pipeline, editorial interface and website run password-protected with PostgreSQL on a dedicated Linux server, with automated deployment and nightly encrypted backup. The public website for families follows next. This repository contains the documentation, the project page and a [code excerpt](code/) that runs on its own.

Project page: <https://bildungsangebote.bh-automation.cloud/en/>

## Screenshots

| Search and filters | Guided search | Editorial review page |
| --- | --- | --- |
| [![Search page with recognised filters and a matching offering](docs/assets/website.webp)](docs/assets/website.webp) | [![Guided search, first of four steps](docs/assets/wegweiser.webp)](docs/assets/wegweiser.webp) | [![Review page with traffic light, recommendation and reasons](docs/assets/redaktion.webp)](docs/assets/redaktion.webp) |

The interface is in German. The screenshots show sample data.

## Background

The city of Zurich has hundreds of education offerings: tutoring and homework help, career choice, music and crafts, sport, counselling, courses for parents. They come from the city and the canton, community centres, libraries, clubs and foundations. Each provider publishes on its own website, with its own structure and its own way of maintaining content. There is no overview of all of them. Parents looking for an offering for their child spend a lot of time searching.

For the pilot, more than 400 sources were analysed and each was assigned a retrieval method.

## AI capabilities and guardrails

The project page shows the [path of an offering step by step](https://bildungsangebote.bh-automation.cloud/en/#flow) and the [main functions with challenge and approach](https://bildungsangebote.bh-automation.cloud/en/#functions).

- **Two-stage extraction.** Beyond the overview page, the pipeline fetches linked detail pages, keeps the article header and reads collapsible date popovers (`data-content`). Separate run-period fields (`from`/`to`) and a strict Pydantic schema keep dates clean. Dates are only taken over when they appear on the page, and never calculated from rules.
- **AI inclusion check with reference cases.** The model checks each offering against five inclusion questions and incorporates decided borderline cases as references. The result is a recommendation (include, unclear or exclude) with reasoning per criterion.
- **Isolated second prompt (now replaced by traffic light).** An extra check for "clear cases" ran in a deliberately separate call on plain offering facts after measurements showed prompt bleed in a combined call. In operation it is now switched off in favour of the deterministic traffic light (green, yellow, red).
- **Evidence check against hallucinations.** Fixed program code checks age figures against the cleaned page text and discards unsupported values. School levels are translated by deterministic logic; plain headings like "Cost and registration" are discarded.
- **Page search, sitemap prefilter and memory.** AI scans sitemaps and menus for entry pages and reports linked third-party providers (verified against real links). For large multi-page sources, code prefilters the sitemap upfront without AI. Per-provider scope and exclusions go to the model scrubbed of personal data; previously rejected offerings are remembered.
- **Learning from decisions.** Rejections with their rule number, decided borderline cases and provider profiles serve as context for the next assessment (in-context learning). When a criterion changes, rejections based on it lose their effect.
- **Evaluations.** After changes to the criteria, the model reassesses offerings that have already been decided. The human decisions are the reference; deviations are reported with their rule number.
- **Natural-language search.** Translates free-text queries into visible, individually removable filters, including age groups and school levels without an exact number. Separate daily budget and a rule-based fallback when unavailable or exhausted.

## Further capabilities

- **Rules check before every request.** robots.txt applies, including rules that only block AI crawlers. A blocked source is skipped and placed on a follow-up list.
- **Economical collection.** Fixed adapters without AI for common templates, Playwright for JavaScript pages, Apache Tika for PDF and Word programmes, hash comparison and a daily budget as a hard stop.
- **Quality and editorial review.** Four-level data model (legal entities → providers → sources → offerings and dates), provider cards, duplicate detection with provider precedence, field locks for manual edits, a decision register and persistent review notes.

## How it works

```mermaid
flowchart LR
    Q[Sources<br/>websites, sitemaps] --> G[Rules check<br/>robots.txt]
    G -->|blocked| N[Follow-up list]
    G -->|allowed| P[Sitemap prefilter<br/>no AI]
    P --> M[Method catalogue<br/>M3–M6, M8]
    M --> H{Content<br/>changed?}
    H -->|no| S[0 tokens]
    H -->|yes| E[Extraction<br/>adapter / LLM + detail pages]
    E --> B[Evidence check &amp;<br/>provider context]
    B --> I[Inclusion check &amp;<br/>rejection memory]
    I --> R[Editorial<br/>traffic light &amp; approval]
    R --> D[(PostgreSQL)]
    D --> W[Website<br/>search, guide]
```

1. **Source register and entry-page search:** Each source has a collection method, a wave and a frequency. An AI-assisted page search helps find new entry pages and linked third-party providers.
2. **Rules check and prefilter:** Before every request a guard checks robots.txt. For large multi-page sources, a sitemap prefilter sorts pages upfront without AI.
3. **Fetch and hash comparison:** HTTP, Playwright or Apache Tika fetch the content including article headers and date popovers. Only changed content moves on.
4. **Extraction and evidence check:** Fixed adapters or a language model with a strict Pydantic schema read overview and detail pages. Code verifies age figures against the page text, drops plain headings and removes personal details before storage.
5. **Context, inclusion check and memory:** The model uses scrubbed provider context, decided borderline cases and rejection memory, assesses the five inclusion questions and writes a short description in its own words.
6. **Editorial review and website:** Editors see traffic light, recommendation and reason, lock manual edits and approve. The website is server-side rendered with a replaceable brand package, without accounts and without tracking.

A background worker for daily collection, expiry checks and link checks is built. It will be activated with regular operation.

## Status

| Metric | Value |
| --- | ---: |
| Sources reviewed in the source analysis | more than 400 |
| Domains (e.g. learning and tutoring, movement and sport) | 6 |
| Automated tests, backend (`pytest`) | more than 1,000 |
| Automated tests, frontend (`vitest`) | 165 |
| Automated script tests, infrastructure (Bats) | 37 |

**Current state:** After the first wave of real sources and the expansion of large multi-page sources with sitemap prefiltering, the application runs with PostgreSQL password-protected on a dedicated Linux server. The website for families is not yet public.

## Technology

| Area | Used |
| --- | --- |
| Backend and pipeline | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, httpx |
| Fetching | sitemap prefilter, Playwright for JavaScript pages, Apache Tika for documents |
| Language models | Kimi K2.6 (Moonshot AI) through an OpenAI-compatible interface, provider interchangeable; strict schema and evidence check |
| Addresses | Swisstopo GeoAdmin, mapped to district and quarter |
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS, replaceable brand package |
| Database | PostgreSQL, four-level model (legal entities → providers → sources → offerings and dates), based on Open Referral HSDS; pgvector planned |
| Operations | Docker Compose behind Traefik on a dedicated Linux server (password-protected), GitHub Actions/GHCR with automatic rollback, nightly restic backup to Cloudflare R2 |
| Development | Claude Code and Google Antigravity, VS Code, Git and GitHub |

The core is separate from the topic configuration. Domains, inclusion rule, school levels, guide and prompts live in configuration files, so the same core can later serve other topics.

## Governance

The principles are described in more detail on the [project page](https://bildungsangebote.bh-automation.cloud/en/#principles):

- **Access only where permitted.** robots.txt is followed before every request, even if it only excludes AI crawlers.
- **Traceable origin.** Every offering is tied to its source. Retrievals and decisions are logged.
- **Factual accuracy and labelling.** Facts come from the provider's website, and missing details stay empty. Code checks ages against the page text; dates are currently checked by a person. The short description is written by the AI and labelled accordingly.
- **Data protection.** Personal data is removed before storage; otherwise a second check blocks approval. The website works without accounts or tracking.
- **Protection of system and data.** Personal logins, encrypted nightly backup, automatic rollback of failed deployments.

## What is in this repository

| Path | Content |
| --- | --- |
| `README.md`, `README.de.md` | This overview in English and German |
| [`code/`](code/) | Excerpt from the pipeline, with tests: robots.txt check, hashing, language model with budget, personal data, quality rules, duplicates |
| [`documentation/architecture.md`](documentation/architecture.md) | Layers, data flow, operations and components |
| [`documentation/pipeline.md`](documentation/pipeline.md) | Method catalogue, prefilter, AI inclusion check, evidence check and budget |
| [`documentation/decisions.md`](documentation/decisions.md) | The 16 key design decisions and their rationale |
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
