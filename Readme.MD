# DataPulse — Web Scraper Dashboard

I built this project to demonstrate a clean, modular approach to web scraping, asset management, and data presentation. It pulls live data from [books.toscrape.com](https://books.toscrape.com), stores it safely in SQLite, and displays it via a lightweight Flask dashboard.

Instead of hiding behind heavy frameworks, heavy ORMs, or bloating the HTML with inline styles, I wrote this using raw SQL, vanilla JavaScript, and an organized asset structure to keep the pipeline lightweight and fast.

---

## Screenshot

> Add your screenshot here! Run the app locally and visit `http://localhost:5000` to capture it.

---

## Technical Highlights & Decisions

- **Resilient Scraping** — Uses `requests` and `BeautifulSoup4` (with `lxml`) to parse 3 pages (~60 books) per run. Includes rotating User-Agents and explicit connection timeouts to mimic real-world scraping etiquette.

- **Database Deduplication** — Rather than wasting application cycles on diffing data, the SQLite database enforces a `UNIQUE` constraint on the book's URL. The scraper uses `INSERT OR IGNORE` to safely drop duplicates on conflict.

- **No-ORM Architecture** — I intentionally bypassed SQLAlchemy. Writing raw SQL queries via Python's built-in `sqlite3` module makes the data access layer highly explicit and transparent for code reviewers.

- **Proper Static Asset Separation** — Custom CSS styling is decoupled entirely from the markup templates. It is cleanly served via Flask's static routing engine, matching production environment asset conventions.

- **Lightweight UI Interaction** — The Flask app serves a single-page dashboard styled with a dark terminal aesthetic. The live title filter and column sorting are handled entirely in Vanilla JavaScript to avoid dragging in massive frontend dependencies.

---

## Project Architecture

```
scaler_dashboard/
│
├── app.py           # Flask application, routing, and flash messages
├── database.py      # SQLite connection management, schema initialization, and raw SQL queries
├── scraper.py       # Scraping pipeline (Session handling, UA rotation, and HTML parsing)
├── requirements.txt # Pinned project dependencies
├── static/
│   └── css/
│       └── dashboard.css  # Extracted custom styling tokens and component definitions
└── templates/
    └── dashboard.html     # Semantic Bootstrap 5 view template (HTML + Vanilla JS)
```

### Modular Structural Choices

**Separation of Concerns** — In `scraper.py`, network fetching (`_fetch_page`) is strictly isolated from HTML parsing (`_parse_books`). This makes the parsing logic deterministic and ready for unit testing against static HTML fixtures.

**Clean Presentation Layer** — `dashboard.html` links to the static stylesheet using Flask's native asset resolver: `url_for('static', filename='css/dashboard.css')`.

**Optimized Connections** — The scraper uses a `requests.Session()` instance across paginated requests to reuse the underlying TCP connection, speeding up sequential page crawls significantly.

---

## Quick Start

### Prerequisites

- Python 3.11 or higher
- `pip`

### Setup & Installation

```bash
# 1. Clone the repo
git clone https://github.com/your-username/datapulse-scraper.git
cd datapulse-scraper

# 2. Configure the virtual environment
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate

# 3. Pull down dependencies
pip install -r requirements.txt
```

### Running the Application

```bash
python app.py
```

Once initialized, navigate your browser to **http://localhost:5000**. The SQLite database file (`datapulse.db`) automatically provisions itself in your root directory on the first page load.

To trigger a scrape, click the **Run Scraper** button directly on the dashboard or hit the `GET /scrape` endpoint manually in your browser.

---

## Database Schema

The database footprint relies on a single table with rigid integrity constraints:

```sql
CREATE TABLE IF NOT EXISTS items (
    id          INTEGER   PRIMARY KEY AUTOINCREMENT,
    title       TEXT      NOT NULL,
    source_url  TEXT      NOT NULL UNIQUE, -- Structural deduplication anchor
    meta_info   TEXT,                      -- Aggregates price + star rating data
    scraped_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## Configurable Knobs

Core constants are exposed cleanly at the top of their respective source files:

| Constant | File | Default | Description |
|---|---|---|---|
| `PAGES_TO_SCRAPE` | `scraper.py` | `3` | Controls target iteration depth inside the catalogue |
| `REQUEST_TIMEOUT` | `scraper.py` | `(5, 15)` | Prevents network hanging issues during page parsing |
| `BASE_URL` | `scraper.py` | `books.toscrape.com` | Scrape target URL |
| `DB_PATH` | `database.py` | `datapulse.db` | Destination path for the local database file |

---

**`ModuleNotFoundError`**
Ensure your virtual environment is activated before running `pip install` and `python app.py`.

**Scraper returns 0 items**
Check your internet connection. `books.toscrape.com` is a public sandbox — if it is temporarily down, the scraper logs a warning per page and returns an empty list rather than crashing.

---

## Next Steps & Production Roadmap

This was built as a focused prototype. If I were taking this to production, the next engineering steps would be:

- [ ] **Asynchronous Scraping** — Offload the extraction loop from the request-response cycle into background workers (Celery or Python `threading`) to ensure the Flask server never encounters blocked workers
- [ ] **Server-Side Pagination** — As the dataset scales past a few hundred records, shift from client-side filtering to SQL `LIMIT` and `OFFSET` queries
- [ ] **CSV Export** — Add a `/export/csv` endpoint to make the scraped dataset downloadable
- [ ] **Docker Support** — Add a `Dockerfile` and `docker-compose.yml` for one-command deployment
- [ ] **Mock Integration Tests** — Build a `pytest` suite mocking out the network layer entirely using static HTML string fixtures to test parsing accuracy

---

## License

MIT — free to use, modify, and distribute.