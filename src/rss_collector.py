import hashlib
import logging
import time
from typing import Dict, List, Set
import cloudscraper
import feedparser
from dateutil import parser
from datetime import datetime

logger = logging.getLogger(__name__)
RATE_LIMIT_SECONDS = 1


def generate_article_id(entry: Dict[str, object], source_url: str) -> str:
    link = entry.get("link")
    if link:
        return hashlib.sha256(link.encode("utf-8")).hexdigest()

    title = str(entry.get("title", ""))
    fallback = f"{source_url}|{title}"
    return hashlib.sha256(fallback.encode("utf-8")).hexdigest()

from bs4 import BeautifulSoup

def clean_summary(text):
    if not text:
        return ""

    soup = BeautifulSoup(text, 'html.parser')
    clean = soup.get_text(separator=" ", strip=True)
    return clean

def clean_date(date_str):
    try:
        # The parser creates a datetime object automatically
        dt = parser.parse(date_str)
        return dt
    except (ValueError, TypeError) as e:
        # print(f"Error parsing {date_str}: {e}")
        return None


def map_to_article(entry: Dict[str, object], country_code: str, country_name: str, source_url: str) -> Dict[str, object]:
    return {
        "id": generate_article_id(entry, source_url),
        "country_code": country_code,
        "country_name": country_name,
        "title": entry.get("title", ""),
        "summary": clean_summary(entry.get("summary", entry.get("summary_detail", entry.get("description", "")))),
        "url": entry.get("link", ""),
        "published_at": clean_date(entry.get("published", entry.get("updated", ""))),
        "source": source_url,
    }


def fetch_rss_feed(url: str) -> Dict[str, object]:
    try:
        scraper = cloudscraper.create_scraper(
            browser={
                'browser': 'chrome',
                'platform': 'windows',
                'desktop': True
            }
        )

        response = scraper.get(url, timeout=30)
        response.raise_for_status()

        # Parse the raw text content with feedparser
        feed = feedparser.parse(response.text)

    except Exception as e:
        logger.exception("Failed to fetch feed: %s", url)
        raise e

    if feed.bozo:
        logger.warning("Feed parser reported a problem for %s: %s", url, getattr(feed, "bozo_exception", "unknown"))

    return feed


def collect_country_news(country: Dict[str, object], seen_ids: Set[str]) -> List[Dict[str, object]]:
    country_code = country.get("code", "unknown")
    country_name = country.get("name", "unknown")
    collected = []

    rss_feeds = country.get("rss_feeds", [])
    if not rss_feeds:
        logger.warning("No RSS feeds configured for country %s", country_name)
        return collected

    for feed_url in rss_feeds:
        try:
            feed = fetch_rss_feed(feed_url)
        except Exception:
            logger.error("Skipping feed due to error: %s", feed_url)
            continue

        entries = getattr(feed, "entries", [])
        # logger.info("Found %d entries for country %s", len(entries),  country_name)
        # logger.info(entries[0])

        for entry in entries:
            article = map_to_article(entry, country_code, country_name, feed_url)
            if not article.get("summary") or not article["summary"].strip():
                continue

            if article["id"] in seen_ids:
                logger.debug("Duplicate article skipped: %s", article["title"])
                continue

            seen_ids.add(article["id"])
            collected.append(article)
        time.sleep(RATE_LIMIT_SECONDS)

    logger.info("Collected %d articles for %s", len(collected), country_name)
    return collected

def collect_all_news(countries: List[Dict[str, object]]) -> List[Dict[str, object]]:
    all_articles = []
    seen_ids = set()

    for country in countries:
        articles = collect_country_news(country, seen_ids)
        all_articles.extend(articles)

    logger.info("Total articles collected: %d", len(all_articles))
    return all_articles
