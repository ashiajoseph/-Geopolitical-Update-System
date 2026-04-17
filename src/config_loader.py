import logging
from pathlib import Path
from typing import Any, Dict, List

import yaml

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent
CONFIG_DIR = ROOT.parent / "config"
CONFIG_FILE = CONFIG_DIR / "countries.yml"


def load_country_config() -> List[Dict[str, Any]]:
    logger.info("Loading country configuration from %s", CONFIG_FILE)
    
    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as handle:
            config = yaml.safe_load(handle)
    except FileNotFoundError:
        logger.exception("Country config file not found: %s", CONFIG_FILE)
        raise
    except yaml.YAMLError:
        logger.exception("Invalid YAML in country config: %s", CONFIG_FILE)
        raise

    if not isinstance(config, dict) or "countries" not in config:
        message = "countries.yml must include a top-level 'countries' key"
        logger.error(message)
        raise ValueError(message)

    countries = config["countries"]
    if not isinstance(countries, list):
        message = "countries entry in countries.yml must be a list"
        logger.error(message)
        raise ValueError(message)

    logger.info("Loaded %d country configurations", len(countries))
    return countries
