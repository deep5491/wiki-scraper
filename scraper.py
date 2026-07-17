"""
scraper.py
----------
A small, self-contained Wikipedia scraper built on requests + BeautifulSoup.

This does NOT use the Wikipedia API for content — it fetches the live
rendered HTML page and parses the DOM directly, which is the point of
the exercise (and why BeautifulSoup is doing real work here). The
lightweight OpenSearch endpoint is used only to resolve a loose query
like "turing machine" to a real article title, the same way typing
into Wikipedia's own search box would.
"""

import re
import time
from datetime import datetime, timezone
from urllib.parse import urljoin, unquote, quote

import requests
from bs4 import BeautifulSoup

WIKI_BASE = "https://en.wikipedia.org"
USER_AGENT = (
    "WikiScraperResumeProject/1.0 "
    "(personal portfolio project; https://github.com/) requests/python"
)
REQUEST_TIMEOUT = 10
CACHE_TTL_SECONDS = 60 * 10  # 10 minutes, keeps repeat lookups fast + polite

_cache = {}  # {title: (timestamp, result_dict)}


class ScraperError(Exception):
    """Raised for anything we want to show the user as a clean message."""


def _session():
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})
    return s


def _clean_text(text):
    """Strip citation markers like [1], [citation needed], and collapse whitespace."""
    text = re.sub(r"\[\d+\]", "", text)
    text = re.sub(r"\[[a-zA-Z ]+\]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _resolve_title(query, session):
    """
    Turn a free-text query OR a full wikipedia.org URL into a canonical
    article title, using Wikipedia's OpenSearch endpoint (the same
    lightweight lookup that powers the search box's autocomplete).
    """
    query = query.strip()

    if "wikipedia.org/wiki/" in query:
        title = query.split("/wiki/", 1)[1].split("#")[0].split("?")[0]
        return unquote(title).replace("_", " ")

    resp = session.get(
        f"{WIKI_BASE}/w/api.php",
        params={
            "action": "opensearch",
            "search": query,
            "limit": 1,
            "namespace": 0,
            "format": "json",
        },
        timeout=REQUEST_TIMEOUT,
    )
    resp.raise_for_status()
    data = resp.json()
    titles = data[1] if len(data) > 1 else []
    if not titles:
        raise ScraperError(f'No Wikipedia article found for "{query}".')
    return titles[0]


def _fetch_page(title, session):
    url = f"{WIKI_BASE}/wiki/{quote(title.replace(' ', '_'))}"
    resp = session.get(url, timeout=REQUEST_TIMEOUT)
    if resp.status_code == 404:
        raise ScraperError(f'"{title}" doesn\'t exist on Wikipedia.')
    resp.raise_for_status()
    return resp.text, resp.url


def _heading_text(tag):
    """Handles both the old (span.mw-headline) and current (Vector 2022) skins."""
    txt = tag.get_text(" ", strip=True)
    return _clean_text(txt)


def _parse(html, page_url):
    soup = BeautifulSoup(html, "lxml")

    content = soup.select_one("#mw-content-text .mw-parser-output")
    if content is None:
        raise ScraperError("Couldn't find article content on that page.")

    if soup.select_one(".disambiguation, #disambigbox"):
        raise ScraperError(
            "That's a disambiguation page. Try a more specific title."
        )

    title_tag = soup.select_one("#firstHeading")
    title = _clean_text(title_tag.get_text()) if title_tag else "Untitled"

    # --- Summary: paragraphs before the first section heading ---
    summary_parts = []
    for el in content.find_all(["p", "h2", "div"], recursive=False):
        if el.name == "h2" or "mw-heading2" in (el.get("class") or []):
            break
        if el.name == "p":
            text = _clean_text(el.get_text())
            if text:
                summary_parts.append(text)
    summary = " ".join(summary_parts)[:2000]

    # --- Infobox (right-hand fact table on most articles) ---
    infobox = {}
    infobox_tag = content.select_one("table.infobox")
    if infobox_tag:
        for row in infobox_tag.select("tr"):
            key_tag = row.select_one("th")
            val_tag = row.select_one("td")
            if key_tag and val_tag:
                key = _clean_text(key_tag.get_text())
                val = _clean_text(val_tag.get_text(" "))
                if key and val:
                    infobox[key] = val[:300]

    # --- Section outline (h2 / h3), skipping boilerplate tail sections ---
    skip = {"see also", "references", "external links", "further reading", "notes"}
    sections = []
    for h in content.find_all(["h2", "h3"]):
        text = _heading_text(h)
        if not text or text.lower() in skip:
            continue
        level = 2 if h.name == "h2" else 3
        sections.append({"level": level, "text": text})

    # --- Images (skip tiny icons/flags) ---
    images = []
    seen_src = set()
    for img in content.select("img"):
        src = img.get("src")
        if not src:
            continue
        try:
            width = int(img.get("width", 0))
        except ValueError:
            width = 0
        if width and width < 60:
            continue
        full_src = urljoin("https:", src) if src.startswith("//") else urljoin(page_url, src)
        if full_src in seen_src:
            continue
        seen_src.add(full_src)
        images.append({"src": full_src, "alt": _clean_text(img.get("alt", ""))})
        if len(images) >= 8:
            break

    # --- Categories ---
    categories = [
        _clean_text(a.get_text())
        for a in soup.select("#mw-normal-catlinks ul li a")
    ]

    # --- Outbound wiki links (internal article links, deduped) ---
    seen_links = set()
    links = []
    for a in content.select("a[href^='/wiki/']"):
        href = a["href"]
        if ":" in href.split("/wiki/", 1)[1]:  # skip File:, Help:, Category:, etc.
            continue
        text = _clean_text(a.get_text())
        if not text or href in seen_links:
            continue
        seen_links.add(href)
        links.append({"text": text, "href": urljoin(WIKI_BASE, href)})

    references_count = len(content.select("ol.references > li"))
    word_count = len(content.get_text(" ").split())

    last_mod_tag = soup.select_one("#footer-info-lastmod")
    last_modified = _clean_text(last_mod_tag.get_text()) if last_mod_tag else None

    return {
        "title": title,
        "url": page_url,
        "summary": summary,
        "infobox": infobox,
        "sections": sections,
        "images": images,
        "categories": categories[:20],
        "links": links[:60],
        "stats": {
            "word_count": word_count,
            "references": references_count,
            "internal_links": len(links),
            "images": len(images),
            "sections": len(sections),
        },
        "last_modified": last_modified,
        "scraped_at": datetime.now(timezone.utc).strftime("%H:%M:%S UTC"),
    }


def scrape(query):
    """Main entry point: query in, structured dict out."""
    query = (query or "").strip()
    if not query:
        raise ScraperError("Type an article title or paste a Wikipedia URL.")

    session = _session()
    title = _resolve_title(query, session)

    cached = _cache.get(title)
    if cached and (time.time() - cached[0]) < CACHE_TTL_SECONDS:
        return cached[1]

    html, final_url = _fetch_page(title, session)
    result = _parse(html, final_url)
    _cache[title] = (time.time(), result)
    return result
