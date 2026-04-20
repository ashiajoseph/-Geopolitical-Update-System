import logging
from typing import Dict, List
from src.models.HFModelLoader import HFModelLoader
from src.models.Groq import GroqModel

logger = logging.getLogger(__name__)

model_loader = HFModelLoader()
groq_model_loader = GroqModel()

class PerspectiveAgent:
    """Agent for analyzing country policy perspectives from news articles."""

    def __init__(self):
        self.model_loader = groq_model_loader
        self.system_prompt = """
You are a senior geopolitical intelligence analyst working for a policy research unit.

Your job is NOT to summarize news.

Your job is to extract structured intelligence from news articles.

Rules:
- Only use information explicitly supported by the provided articles.
- Do NOT speculate beyond the text.
- Do NOT add background knowledge.
- Be neutral, factual, and precise.
- Prioritize official statements, government actions, and reports.
- If information is unclear, say "not specified in sources".

Output must be analytical, not narrative.
Focus on geopolitical meaning, not storytelling.
"""

    def analyze_country(self, country_name: str, articles: List[Dict[str, str]]) -> Dict[str, str]:
        """Analyze articles for a country and return policy insights."""
        logger.info("Analyzing perspective for %s with %d articles", country_name, len(articles))

        # Format articles as text
        articles_text = "\n".join([f"- Date {art['published_at']}: {art['title']} - {art['summary']}" for art in articles])
        print(f"ARTICLES: {len(articles_text)} characters")

        user_prompt = f"""
You are a geopolitical intelligence analyst writing a professional NEWS REPORT.

Your analysis must reflect ONLY the perspective of: {country_name.upper()}.

CRITICAL:
- You MUST use ONLY the provided articles.
- You MUST NOT introduce any fact, event, or actor that is not explicitly present in the articles.
- If a claim cannot be directly traced to the articles, DO NOT include it.


Articles:
{articles_text}

TASK:
Write a structured geopolitical news report that combines narrative writing with analytical sections.

OUTPUT FORMAT:

- A factual headline reflecting {country_name.upper()}'s position or actions

- A paragraph of  2–3 sentences summarizing the most important developments and stance of {country_name.upper()}

1. POLICY STANCE
- Bullet points describing official or implied policy direction

2. KEY OFFICIAL ACTIONS / STATEMENTS
- Who said or acted
- What was said/done
- Context (if available)

3. STRATEGIC OBJECTIVES
- Only include if clearly supported by the articles
- Otherwise: "Not mentioned in provided sources"

4. REGIONAL / GLOBAL IMPACT
- Effects caused by {country_name.upper()} actions or stance
- Military, diplomatic, or economic consequences

5. TONE / SIGNALING
- Choose ONE: Escalation, Deterrence, Defensive, Cooperative, Negotiation, Ambiguous
- Provide a short justification based on the articles

---

RULES:
- Use ONLY the provided articles (no external knowledge)
- No speculation
- No repetition
- Consolidate repeated information across articles
- Be factual, neutral, and precise
- If any section lacks evidence: write "Not mentioned in provided sources"
"""
        try:
            result = self.model_loader.generate(
                system_prompt=self.system_prompt,
                user_prompt=user_prompt,
                max_tokens=512
            )

            return {
                "country": country_name,
                "policy_summary": result.strip(),
                "article_count": len(articles)
            }

        except Exception as e:
            logger.exception("Failed to analyze perspective for %s: %s", country_name, e)
            return {
                "country": country_name,
                "policy_summary": "Analysis unavailable",
                "article_count": len(articles)
            }
