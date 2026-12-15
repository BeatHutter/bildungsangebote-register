from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from typing import Any
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup, Comment, NavigableString, Tag
from pydantic import BaseModel

BOILERPLATE_TAGS: tuple[str, ...] = (
    "script",
    "style",
    "noscript",
    "svg",
    "nav",
    "footer",
    "header",
    "iframe",
)

_BLOCK_TAGS: frozenset[str] = frozenset(
    {
        "address",
        "article",
        "aside",
        "blockquote",
        "dd",
        "div",
        "dl",
        "dt",
        "figcaption",
        "figure",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "hr",
        "li",
        "main",
        "ol",
        "p",
        "pre",
        "section",
        "table",
        "tr",
        "ul",
    }
)

_TABLE_CELL_TAGS: frozenset[str] = frozenset({"td", "th"})
_IGNORED_HREF_SCHEMES: tuple[str, ...] = ("mailto:", "tel:", "javascript:", "data:")


class CleanedPage(BaseModel):
    """Boilerplate-stripped HTML content with deterministic hash and absolute links."""

    title: str
    cleaned_text: str
    content_hash: str
    links: list[str]


def _normalize_text(text: str) -> str:
    """Normalize Unicode, line breaks, and horizontal whitespace deterministically."""
    normalized = unicodedata.normalize("NFC", text)
    normalized = normalized.replace("\r\n", "\n").replace("\r", "\n")
    lines = [
        re.sub(r"[ \t\f\v]+", " ", line).strip()
        for line in normalized.split("\n")
    ]
    return "\n".join(line for line in lines if line)


def _collapse_inline(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


def _extract_block_text(node: Tag | NavigableString, parts: list[str]) -> None:
    """Extract text while preserving block-element line breaks and inline flow."""
    if isinstance(node, Comment):
        return
    if isinstance(node, NavigableString):
        text = str(node)
        if text:
            # Zeilenumbrüche im HTML-Quelltext innerhalb von Fliesstext wie Leerzeichen behandeln.
            parts.append(re.sub(r"[\r\n]+", " ", text))
        return

    name = (node.name or "").lower()
    if name == "br":
        parts.append("\n")
        return

    is_block = name in _BLOCK_TAGS
    is_cell = name in _TABLE_CELL_TAGS

    if is_block:
        parts.append("\n")

    for child in node.children:
        if isinstance(child, (Tag, NavigableString)):
            _extract_block_text(child, parts)

    if is_block:
        parts.append("\n")
    elif is_cell:
        parts.append(" ")


def _extract_links(soup: BeautifulSoup, base_url: str) -> list[str]:
    """Resolve and deduplicate absolute http(s) links from anchor tags."""
    seen: set[str] = set()
    links: list[str] = []

    for anchor in soup.find_all("a", href=True):
        raw_href = str(anchor["href"]).strip()
        if not raw_href or raw_href.startswith("#"):
            continue
        if raw_href.lower().startswith(_IGNORED_HREF_SCHEMES):
            continue

        resolved = urljoin(base_url, raw_href)
        parsed = urlsplit(resolved)
        scheme = parsed.scheme.lower()
        if scheme not in {"http", "https"} or not parsed.netloc:
            continue

        canonical = urlunsplit(
            (scheme, parsed.netloc, parsed.path, parsed.query, "")
        )
        if canonical not in seen:
            seen.add(canonical)
            links.append(canonical)

    return links


def _extract_main_text(soup: BeautifulSoup) -> str:
    """Prefer <main>, then top-level <article> elements, then <body>, else full soup."""
    main_tag = soup.find("main")
    if isinstance(main_tag, Tag):
        parts: list[str] = []
        _extract_block_text(main_tag, parts)
        text = _normalize_text("".join(parts))
        if text:
            return text

    articles = [
        tag
        for tag in soup.find_all("article")
        if isinstance(tag, Tag) and tag.find_parent("article") is None
    ]
    if articles:
        article_texts: list[str] = []
        for article in articles:
            parts = []
            _extract_block_text(article, parts)
            cleaned = _normalize_text("".join(parts))
            if cleaned:
                article_texts.append(cleaned)
        if article_texts:
            return "\n".join(article_texts)

    body = soup.body if isinstance(soup.body, Tag) else soup
    parts = []
    _extract_block_text(body, parts)
    return _normalize_text("".join(parts))


def compute_content_hash(text: str) -> str:
    """Compute SHA-256 hex digest of UTF-8 normalized text."""
    normalized = _normalize_text(text)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def compute_item_hash(facts: dict[str, Any]) -> str:
    """Compute order-independent SHA-256 hex digest of canonical JSON facts."""
    canonical = json.dumps(facts, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def clean_html(html: str, base_url: str, max_chars: int = 20000) -> CleanedPage:
    """Parse HTML, strip boilerplate, resolve links, hash full main text, and truncate."""
    soup = BeautifulSoup(html, "lxml")

    title = ""
    if soup.title is not None:
        title = _collapse_inline(soup.title.get_text(" "))
    if not title:
        first_h1 = soup.find("h1")
        if isinstance(first_h1, Tag):
            title = _collapse_inline(first_h1.get_text(" "))

    for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
        comment.extract()

    for tag in soup.find_all(BOILERPLATE_TAGS):
        tag.decompose()

    links = _extract_links(soup, base_url)
    full_cleaned_text = _extract_main_text(soup)
    content_hash = compute_content_hash(full_cleaned_text)
    cleaned_text = (
        full_cleaned_text[:max_chars] if max_chars >= 0 else full_cleaned_text
    )

    return CleanedPage(
        title=title,
        cleaned_text=cleaned_text,
        content_hash=content_hash,
        links=links,
    )
