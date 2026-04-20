import logging
from typing import Dict, List

from src.models.HFModelLoader import HFModelLoader

logger = logging.getLogger(__name__)

model_loader = HFModelLoader()



class TrendRiskAgent:
    """Agent for identifying trends and emerging risks."""

    def __init__(self):
        self.model_loader = model_loader
        self.system_prompt = """
You are a geopolitical risk analyst specializing in trend identification and strategic forecasting.
Your task is to analyze news patterns and identify emerging risks, escalation signals, and geopolitical trends.
Focus on conflict escalation, alliance shifts, and systemic risks. Be analytical and forward-looking.
"""

    def analyze_trends(self, all_articles: List[Dict[str, str]]) -> Dict[str, str]:
        """Analyze trends and risks across all articles."""
        logger.info("Analyzing trends for %d articles", len(all_articles))

        # Format all articles for trend analysis
        articles_text = "\n".join([f"- {art['title']}: {art['summary']}" for art in all_articles[:10]])

        user_prompt = f"""
Analyze these geopolitical news developments and identify trends/risks:

Articles:
{articles_text}

Provide analysis in 3-5 bullets:
- Emerging geopolitical trends
- Escalation signals or de-escalation indicators
- Alliance shifts or diplomatic changes
- Systemic risks (economic, security, humanitarian)
- Key uncertainties or flashpoints

Be analytical and forward-looking."""

        try:
            result = self.model_loader.generate(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
            )

            return {
                "trend_analysis": result.strip(),
                "total_articles": len(all_articles)
            }
        except Exception as e:
            logger.exception("Failed to analyze trends: %s", e)
            return {
                "trend_analysis": "Trend analysis unavailable",
                "total_articles": len(all_articles)
            }
