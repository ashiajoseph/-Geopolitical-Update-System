import logging
from pathlib import Path
from typing import List, Dict, Set

from src.config_loader import load_country_config
from src.rss_collector import collect_country_news
from src.supabase_client import SupabasePersistence

# Configure paths
ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = ROOT / "logs"
REPORT_DIR = ROOT / "reports"

LOG_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


def main() -> None:
    logger.info("Starting Geopolitical Update System")

    try:
        countries = load_country_config()
    except Exception:
        logger.error("Unable to load country configuration. Exiting.")
        return

    seen_ids: Set[str] = set()
    all_articles: List[Dict[str, object]] = []

    for country in countries:
        articles = collect_country_news(country, seen_ids)
        all_articles.extend(articles)

    logger.info("Total articles collected: %d", len(all_articles))

    persistence = SupabasePersistence()
    if persistence.ready:
        persistence.save_raw_articles(all_articles)
    else:
        logger.warning("Supabase persistence is unavailable. Raw articles will not be saved.")

    logger.info("Finished initial startup")


if __name__ == "__main__":
    main()
