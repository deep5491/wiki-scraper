# Wiki, Parsed.

A small Flask app that scrapes a live Wikipedia article and pulls out
its structured parts — summary, infobox, section outline, internal
links, images — using `requests` + `BeautifulSoup`, no Wikipedia API
content endpoints involved.

Give it a title ("Ada Lovelace"), a loose search phrase ("turing
machine"), or a full `wikipedia.org` URL, and it fetches the rendered
page and parses the DOM directly.

## How it works

- `scraper.py` — the actual scraping logic. Resolves your query to a
  real article title (via Wikipedia's lightweight OpenSearch
  endpoint, the same thing that powers the search box's
  autocomplete), fetches the article's live HTML with a descriptive
  `User-Agent`, and parses it with BeautifulSoup: infobox table,
  paragraph summary, `h2`/`h3` outline, internal `/wiki/` links,
  content images, category tags, reference count. Results are cached
  in memory for 10 minutes per title so repeat lookups don't hammer
  Wikipedia.
- `app.py` — a two-route Flask app: `/` serves the page,
  `/api/scrape` takes a query and returns the parsed JSON.
- `templates/` + `static/` — the frontend: vanilla HTML/CSS/JS, no
  build step, no frontend framework.

## Run it locally

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Put it live

The app needs a real Python process running (it's not a static
site), so it needs a host that runs Flask, not GitHub Pages. Two easy
free options:

### Render (recommended — free tier, no credit card)

1. Push this folder to a GitHub repo.
2. On [render.com](https://render.com), **New → Web Service**, connect
   the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Deploy. Render gives you a URL like
   `https://your-app-name.onrender.com` — that's what goes on your
   resume/portfolio.

Free-tier services on Render sleep after inactivity, so the first
request after a while takes a few seconds to wake up — worth a line
in your portfolio write-up so it doesn't look broken to a reviewer.

### PythonAnywhere (alternative, also free)

1. Upload the project files (or `git clone` your repo) in a Bash
   console on [pythonanywhere.com](https://www.pythonanywhere.com).
2. `pip install --user -r requirements.txt`
3. **Web** tab → **Add a new web app** → Flask → point it at
   `app.py`.
4. Reload. You get a URL like `yourname.pythonanywhere.com`.

## For your resume

A couple of bullet options, pick what's true for how you built it:

> Built and deployed a live Wikipedia scraping tool (Python, Flask,
> BeautifulSoup) that parses live article HTML into structured
> data — summary, infobox, sections, links — with a custom
> minimal frontend.

> Wrote a DOM-parsing scraper handling two different Wikipedia skin
> layouts, with query resolution, in-memory caching, and graceful
> error handling for missing/disambiguation pages; shipped as a
> Flask app with a hand-built vanilla JS frontend.

## Notes on being a polite scraper

- Sends one request per lookup, with a descriptive `User-Agent`
  identifying the project — not a bulk crawler.
- Caches each article for 10 minutes to avoid repeat hits.
- If you extend this, Wikipedia's own [REST API](https://en.wikipedia.org/api/rest_v1/)
  is worth knowing about too — this project deliberately parses raw
  HTML instead, since that's the skill being demonstrated.
# wiki-scraper
# wiki-scraper
# wiki-scraper
# wiki-scraper
