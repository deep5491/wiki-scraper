
# Wiki, Parsed.

A lightweight Python/Flask web application designed to scrape live Wikipedia articles and cleanly map their unstructured HTML elements into highly organized JSON data. 

Rather than relying on Wikipedia's ready-made API content endpoints, this project targets raw DOM hierarchies using `requests` and `BeautifulSoup`. It is designed to demonstrate foundational backend engineering skills: data parsing, handling layout inconsistencies, query normalization, and performance caching.

---

## Technical Overview

The pipeline mirrors a robust extraction flow: it targets the resource website, processes raw layout blocks, exposes programmatic querying via local endpoints, and handles in-memory data storage to avoid unnecessary downstream traffic.

[User Request / Search] ──> [OpenSearch Query Resolution] ──> [HTML Scrape & Processing]
│
[JSON API / Web UI]   <──   [10-Minute TTL Cache Store]    <── [BeautifulSoup Parsing]


### Key Highlights
- **Smart Query Handling:** Processes raw text terms (e.g., `"turing machine"`), explicit encyclopedic titles (`"Ada Lovelace"`), or direct `wikipedia.org` source URLs.
- **Deep Component Extraction:** Safely parses dynamic target elements—including structured infobox tables, direct paragraph summaries, complete `h2`/`h3` section maps, internal wiki links, images, content category tags, and reference metrics.
- **Cache-Layer Optimization:** Built with a custom, lightweight in-memory cache system. Extracted articles are retained for 10 minutes to protect upstream servers from repetitive, high-frequency lookups.
- **Decoupled Client-Server Layout:** Fast, framework-free frontend constructed with vanilla HTML/CSS/JS that communicates directly with a microservice Flask backend.

---

## Project Structure

```text
├── app.py                 # Flask app engine & routing matrix (/, /api/scrape)
├── scraper.py             # Business logic: Caching mechanisms, DOM normalization, BeautifulSoup filters
├── requirements.txt       # Engine dependencies (Flask, beautifulsoup4, requests, gunicorn)
├── static/                # Client asset resources (Vanilla JS pipelines & modern layout styling)
└── templates/             # Server-rendered HTML documents
