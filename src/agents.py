import logging
from typing import Dict, List

from src.models.HFModelLoader import HFModelLoader

logger = logging.getLogger(__name__)

# Initialize model loader
model_loader = HFModelLoader(model_name="meta-llama/Llama-3.1-8B-Instruct")


class PerspectiveAgent:
    """Agent for analyzing country policy perspectives from news articles."""

    def __init__(self):
        self.model_loader = model_loader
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
You are a geopolitical intelligence analyst.
Your task is to analyze news articles strictly from the perspective of: {country_name.upper()}.
Use ONLY the articles below:

Articles:
{articles_text}

TASK:
Extract structured geopolitical intelligence.

Return output in the following format:

1. POLICY STANCE
- Bullet points describing official or implied policy direction

2. KEY OFFICIAL ACTIONS / STATEMENTS
- Who said
- What action or statement
- Context (if available)

3. STRATEGIC OBJECTIVES (if explicitly implied in sources)
- Only include if clearly supported by the articles

4. REGIONAL / GLOBAL IMPACT
- Effects caused by {country_name} actions or stance
- Military, diplomatic, or economic consequences

5. TONE / SIGNALING
- Choose from: Escalation, Deterrence, Defensive, Cooperative, Negotiation, Ambiguous
- Provide brief justification from the articles

RULES:
- No repetition
- No general world knowledge
- No speculation
- If multiple articles repeat the same idea → consolidate
- If missing: write "Not mentioned in provided sources"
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
