"""
Scraping pipeline targeting books.toscrape.com.
Maintains persistent TCP sessions and partitions network tasks from DOM parsing.
"""

import random
import logging
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
PAGES_TO_SCRAPE = 3
REQUEST_TIMEOUT = (5, 15)

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/124.0.0.0 Safari/537.36",
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def _build_session() -> requests.Session:
    """Creates a requests context manager pre-loaded with a rotating browser identity."""
    session = requests.Session()
    session.headers.update({"User-Agent": random.choice(USER_AGENTS)})
    return session


def _fetch_page(session: requests.Session, url: str) -> BeautifulSoup | None:
    """Performs HTTP GET requests with targeted error catching to shield workflows."""
    try:
        response = session.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        return BeautifulSoup(response.text, "lxml")
    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
        logger.warning(f"Network transport issue with {url}: {e}")
    except requests.exceptions.HTTPError as e:
        logger.warning(f"Server responded with bad status code for {url}: {e}")
    except requests.exceptions.RequestException as e:
        logger.warning(f"Unhandled request payload failure on {url}: {e}")
    return None


def _parse_books(soup: BeautifulSoup, page_url: str) -> list[dict]:
    """Extracts unstructured HTML elements and normalizes them into structured schemas."""
    books = []
    
    for article in soup.select("article.product_pod"):
        title_tag = article.select_one("h3 > a")
        if not title_tag:
            continue  # Safeguard against unexpected card structures
            
        title = title_tag.get("title", title_tag.text).strip()
        source_url = urljoin(page_url, title_tag.get("href", ""))

        price_tag = article.select_one("p.price_color")
        price = price_tag.text.strip() if price_tag else "N/A"

        rating_tag = article.select_one("p.star-rating")
        rating_word = rating_tag["class"][1] if rating_tag and len(rating_tag["class"]) > 1 else "Unknown"
        
        rating_map = {
            "One": "⭐ 1/5", "Two": "⭐⭐ 2/5", "Three": "⭐⭐⭐ 3/5",
            "Four": "⭐⭐⭐⭐ 4/5", "Five": "⭐⭐⭐⭐⭐ 5/5",
        }
        rating = rating_map.get(rating_word, rating_word)

        books.append({
            "title": title,
            "source_url": source_url,
            "meta_info": f"{price} | {rating}"
        })

    return books


def run_scraper() -> dict:
    """
    Primary interface exposing the extraction engine. 
    Handles state management across the specified page limits.
    """
    session = _build_session()
    all_items = []
    errors = 0

    for page_num in range(1, PAGES_TO_SCRAPE + 1):
        page_url = BASE_URL if page_num == 1 else urljoin(BASE_URL, f"catalogue/page-{page_num}.html")
        logger.info(f"Targeting batch index {page_num}: {page_url}")
        
        soup = _fetch_page(session, page_url)
        if soup is None:
            errors += 1
            continue

        books = _parse_books(soup, page_url)
        all_items.extend(books)

    session.close()

    return {
        "items": all_items,
        "pages_scraped": PAGES_TO_SCRAPE - errors,
        "errors": errors,
    }