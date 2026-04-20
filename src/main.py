import logging
from pathlib import Path
from typing import List, Dict
from src.agents.collect_reports import collect_reports
from src.config_loader import load_country_config
from src.rss_collector import collect_all_news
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
    all_articles: List[Dict[str, object]] = collect_all_news(countries)

    persistence = SupabasePersistence()
    if persistence.ready:
        try:
            persistence.save_raw_articles(all_articles)
            logger.info("Raw articles saved to Supabase (simulated)")
        except Exception:
            logger.warning("Supabase persistence failed, continuing without persistence.")
    else:
        logger.warning("Supabase persistence is unavailable. Raw articles will not be saved.")


    reports = collect_reports(all_articles, countries)


if __name__ == "__main__":
    main()
