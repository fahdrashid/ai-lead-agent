import os
import re
import logging
from urllib.parse import urljoin, urlparse
from firecrawl import FirecrawlApp

logger = logging.getLogger(__name__)


def normalize_url(url: str) -> str:
    """Ensure the URL has a scheme."""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def find_relevant_pages(base_url: str) -> list[str]:
    """Generate likely URLs for about and services pages."""
    parsed = urlparse(base_url)
    base = f"{parsed.scheme}://{parsed.netloc}"

    candidates = [
        base_url,
        urljoin(base, "/about"),
        urljoin(base, "/about-us"),
        urljoin(base, "/services"),
        urljoin(base, "/products"),
        urljoin(base, "/what-we-do"),
    ]
    return candidates


def scrape_website(url: str) -> dict[str, str]:
    """
    Scrape a website using Firecrawl API.
    Returns a dict mapping page labels to their markdown content.
    """
    api_key = os.getenv("FIRECRAWL_API_KEY")
    if not api_key:
        raise ValueError("FIRECRAWL_API_KEY environment variable is not set")

    app = FirecrawlApp(api_key=api_key)
    url = normalize_url(url)
    pages = find_relevant_pages(url)

    scraped: dict[str, str] = {}

    # Always scrape the main page
    logger.info(f"Scraping main page: {url}")
    try:
        result = app.scrape_url(url, params={"formats": ["markdown"]})
        if result and result.get("markdown"):
            scraped["main"] = result["markdown"][:15000]  # limit token usage
    except Exception as e:
        logger.warning(f"Failed to scrape main page {url}: {e}")

    if not scraped:
        raise RuntimeError(
            f"Could not scrape the main page at {url}. "
            "Please check that the URL is valid and the site is accessible."
        )

    # Try to scrape secondary pages (about, services, etc.)
    for page_url in pages[1:]:  # skip main page (already done)
        label = urlparse(page_url).path.strip("/").replace("-", "_") or "home"
        try:
            logger.info(f"Scraping secondary page: {page_url}")
            result = app.scrape_url(page_url, params={"formats": ["markdown"]})
            if result and result.get("markdown"):
                content = result["markdown"][:8000]
                # Skip if it's basically the same as main page
                if scraped.get("main") and _similarity(content, scraped["main"]) > 0.85:
                    continue
                scraped[label] = content
        except Exception as e:
            logger.debug(f"Could not scrape {page_url}: {e}")
            continue

        # Stop after getting 3 pages total to keep costs down
        if len(scraped) >= 3:
            break

    return scraped


def _similarity(a: str, b: str) -> float:
    """Quick and dirty similarity check using set overlap of words."""
    words_a = set(a.lower().split())
    words_b = set(b.lower().split())
    if not words_a or not words_b:
        return 0.0
    intersection = words_a & words_b
    return len(intersection) / min(len(words_a), len(words_b))
