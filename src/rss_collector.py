import hashlib
import logging
import time
from typing import Dict, List, Set

import feedparser

logger = logging.getLogger(__name__)
RATE_LIMIT_SECONDS = 1


def generate_article_id(entry: Dict[str, object], source_url: str) -> str:
    link = entry.get("link")
    if link:
        return hashlib.sha256(link.encode("utf-8")).hexdigest()

    title = str(entry.get("title", ""))
    fallback = f"{source_url}|{title}"
    return hashlib.sha256(fallback.encode("utf-8")).hexdigest()


def map_to_article(entry: Dict[str, object], country_code: str, source_url: str) -> Dict[str, object]:
    return {
        "id": generate_article_id(entry, source_url),
        "country": country_code,
        "title": entry.get("title", ""),
        "summary": entry.get("summary_detail", entry.get("summary", entry.get("content", ""))),
        "url": entry.get("link", ""),
        "published_at": entry.get("published", entry.get("updated", "")),
        "source": source_url,
    }


def fetch_rss_feed(url: str) -> Dict[str, object]:
    logger.info("Fetching RSS feed: %s", url)
    try:
        feed = feedparser.parse(url)
    except Exception:
        logger.exception("Failed to parse RSS feed: %s", url)
        raise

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
            article = map_to_article(entry, country_code, feed_url)
            if article["id"] in seen_ids:
                logger.debug("Duplicate article skipped: %s", article["title"])
                continue

            seen_ids.add(article["id"])
            collected.append(article)

        time.sleep(RATE_LIMIT_SECONDS)

    logger.info("Collected %d articles for %s", len(collected), country_name)
    return collected
