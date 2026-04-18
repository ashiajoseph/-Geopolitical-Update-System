import logging
import os
from pathlib import Path
from typing import Dict, List, Optional
from urllib import response

from dotenv import load_dotenv
from supabase import create_client, Client

logger = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT / ".env"


class SupabasePersistence:
    def __init__(self) -> None:
        self.client: Optional[Client] = None
        self.table_name = os.getenv("SUPABASE_RAW_TABLE", "articles")
        self._load_environment()
        self._create_client()

    def _load_environment(self) -> None:
        if ENV_FILE.exists():
            load_dotenv(dotenv_path=ENV_FILE)
            logger.info("Loaded environment variables from %s", ENV_FILE)
        else:
            logger.warning("No .env file found at %s. Using environment variables if set.", ENV_FILE)

    def _create_client(self) -> None:
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")

        if not url or not key:
            logger.error("SUPABASE_URL and SUPABASE_KEY must be set to use Supabase persistence")
            return

        try:
            self.client = create_client(url, key)
            logger.info("Supabase client initialized")
        except Exception:
            logger.exception("Failed to initialize Supabase client")

    @property
    def ready(self) -> bool:
        return self.client is not None

    def save_raw_articles(self, articles: List[Dict[str, object]]) -> None:
        if not articles:
            logger.info("No raw articles to save to Supabase")
            return

        try:
            response = self.client.table(self.table_name).insert(articles).execute()
        except Exception:
            logger.exception("Failed to save articles to Supabase")
            return

        if hasattr(response, "data"):
            logger.info("Inserted rows: %s", len(response.data))
        else:
            logger.warning("No data returned from Supabase")
