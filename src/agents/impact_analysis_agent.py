import logging
from random import random
from typing import Dict, List
from src.models.HFModelLoader import HFModelLoader
from src.models.Groq import GroqModel

import random

logger = logging.getLogger(__name__)

model_loader = HFModelLoader()
groq_model_loader = GroqModel()


class ImpactAnalysisAgent:
    "Analyze cross-country and global impacts  geopolitical developments."

    def __init__(self):
        self.model_loader = groq_model_loader
        self.system_prompt = """
You are a geopolitical analyst specializing in cross-border impact assessment.

Your task is to analyze geopolitical developments and identify their effects on countries, regions, and global systems.

CRITICAL SCOPE:
- EXCLUDE analysis of the United States, Iran, and Israel as target countries
- Focus ONLY on how developments affect OTHER countries, regions, and global systems
"""

    def analyze_impacts(self, all_articles: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Analyze impacts across all collected articles."""

        logger.info("Analyzing impacts for random 150 articles due to context length limits")

        random.shuffle(all_articles)
        articles_text = "\n".join(f"- {art['title']}: {art['summary']}" for art in all_articles[:150])

        user_prompt = f"""
You are analyzing geopolitical developments across multiple countries.

Articles:
{articles_text}

TASK:
Analyze how these developments affect OTHER countries and global systems.
Focus on cross-border and systemic impacts.

OUTPUT FORMAT:

1. AFFECTED COUNTRIES / REGIONS
- Which countries or regions are impacted
- How they are affected (direct or indirect)

2. ECONOMIC IMPACTS
- Trade disruptions, sanctions, markets, energy supply
- Mention specific sectors if stated

3. POLITICAL / DIPLOMATIC IMPACTS
- Alliances, tensions, negotiations, international responses

4. HUMANITARIAN IMPACTS
- Civilian effects, displacement, aid, infrastructure damage

5. GLOBAL SYSTEM EFFECTS
- Energy markets, global security, supply chains, international stability


RULES:
- Focus ONLY on impacts beyond the source country
- No speculation
- No repetition
- Only use evidence from the articles
- If missing: write "Not mentioned in provided sources"
"""

        try:
            result = self.model_loader.generate(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
            )

            return {
                "source_country": "all",
                "impact_summary": result.strip(),
                "article_count": len(all_articles),
            }
        except Exception as e:
            logger.exception("Failed to analyze impacts: %s", e)

        return {
            "source_country": "all",
            "impact_summary": "Impact analysis unavailable due to an error during processing.",
            "article_count": len(all_articles),
        }
