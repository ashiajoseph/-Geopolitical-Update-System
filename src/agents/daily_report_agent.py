import logging
from typing import Dict, List
from datetime import datetime
from src.models.HFModelLoader import HFModelLoader
from src.models.Groq import GroqModel

logger = logging.getLogger(__name__)

model_loader = HFModelLoader()
groq_model_loader = GroqModel()
class DailyReportAgent:
    """Agent for generating a daily geopolitical situation report."""

    def __init__(self):
        self.model_loader = groq_model_loader

        self.system_prompt = """
You are a senior geopolitical intelligence analyst producing a DAILY SITUATION REPORT.

Your role:
- Identify what actually happened today
- Prioritize major geopolitical developments
- Connect related events into a coherent picture

Rules:
- Use ONLY provided articles
- No speculation
- No background knowledge
- Focus on events, actions, and developments
- Be concise, structured, and factual
"""

    def generate_daily_report(self, articles: List[Dict[str, str]]) -> Dict[str, str]:
        logger.info("Generating daily report from %d articles", len(articles))
        if (len(articles) > 250):
            return {}

        articles_text = "\n".join([
            f"- {art['published_at']}: {art['title']} - {art['summary']}"
            for art in articles
        ])

        user_prompt = f"""
You are writing a DAILY GEOPOLITICAL SITUATION REPORT for {datetime.now().date()}.

Articles:
{articles_text}

TASK:
Summarize what happened today across geopolitical developments.

OUTPUT FORMAT:

- 3–4 sentences summarizing the key events of the day
- Bullet points of the most important events
- Each bullet should describe ONE development clearly
- Cross-cutting patterns (e.g., escalation, diplomacy, sanctions)

SIGNAL ASSESSMENT:
- Overall tone of the day (Escalation / Stability / Fragmentation / Negotiation)
- Brief justification

RULES:
- Only use provided articles
- No repetition
- No speculation
- Merge duplicate stories into one
- If a section has no data: "Not mentioned in provided sources"
"""

        try:
            result = self.model_loader.generate(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
                max_tokens=700
            )

            return {
                "date": datetime.now().date(),
                "report": result.strip(),
                "article_count": len(articles)
            }

        except Exception as e:
            logger.exception("Failed to generate daily report: %s", e)
            return {
                "date": datetime.now().date(),
                "report": "Daily report unavailable",
                "article_count": len(articles)
            }
