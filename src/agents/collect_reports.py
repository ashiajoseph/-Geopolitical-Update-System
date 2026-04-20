
from datetime import date
import time
from typing import Dict, List
from src.agents.daily_report_agent import DailyReportAgent
from src.agents.perspective_agent import PerspectiveAgent
from src.agents.impact_analysis_agent import ImpactAnalysisAgent
import logging

logger = logging.getLogger(__name__)

def collect_reports(all_articles: List[Dict[str, object]], countries: List[Dict[str, object]]) -> Dict[str, object]:
    """
    Main function to generate:
    - Daily report
    - Country perspectives
    - Global impact analysis
    """

    # Daily Report
    todays_articles = [a for a in all_articles if a["published_at"].date() == date.today()]
    report_agent = DailyReportAgent()
    todays_updates = report_agent.generate_daily_report(todays_articles)

    # Perspectives (per country)
    perspectives = []
    perspective_agent = PerspectiveAgent()
    for country in countries:
        country_code = country["code"]
        country_name = country["name"]
        country_articles = [art for art in all_articles if art["country_code"] == country_code]
        if country_articles:
            perspective = perspective_agent.analyze_country(country_name, country_articles)
            perspectives.append(perspective)
            time.sleep(30)  # Brief pause before calling the model

    # Global Impact Analysis
    impact_agent = ImpactAnalysisAgent()
    impacts = impact_agent.analyze_impacts(all_articles)

    # trend_agent = TrendRiskAgent()
    # trends = trend_agent.analyze_trends(all_articles)

    logger.info("Report collection completed")
    return {
        "todays_updates": todays_updates,
        "perspectives": perspectives,
        "impacts": impacts,
    }
