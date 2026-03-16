import json
from openai import OpenAI
from loguru import logger
from config import settings

client = OpenAI(
    base_url=settings.NVIDIA_BASE_URL,
    api_key=settings.NVIDIA_API_KEY
)

SYSTEM_PROMPT = """You are a senior geopolitical risk analyst at a tier-1 hedge fund.
Your specialization is quantifying the financial market impact of global conflict events.

Given a conflict event, respond with ONLY a valid JSON object matching this EXACT schema:
{
  "risk_score": <float 0-100, where 100=nuclear war>,
  "severity": <int 1-5>,
  "event_type": <string: one of "armed_conflict"|"sanctions"|"nuclear"|"cyber"|"protest"|"coup">,
  "affected_assets": [
    {
      "ticker": <string: exact Yahoo Finance ticker>,
      "direction": <string: "up" or "down">,
      "magnitude": <float 0.0-1.0, where 1.0=maximum impact>,
      "reason": <string: max 80 characters explaining the causal link>,
      "asset_class": <string: "commodity"|"equity"|"etf"|"currency"|"crypto">
    }
  ],
  "escalation_likelihood": <float 0.0-1.0 probability of escalation in 48 hours>,
  "analyst_note": <string: max 200 characters, professional analyst tone>
}

Rules:
- Return ONLY the JSON object. No markdown. No explanation. No preamble.
- Include minimum 3 and maximum 8 affected assets.
- Always include GLD (gold) if risk_score > 50.
- Always include VIX if risk_score > 70.
- Tickers must be valid Yahoo Finance tickers."""

def rule_based_fallback_score(event_data: dict) -> dict:
    """Fallback logic if AI API fails."""
    # Simple rule-based logic from PRD patterns
    severity = event_data.get("severity", 1)
    return {
        "risk_score": severity * 20.0,
        "severity": severity,
        "event_type": "armed_conflict",
        "affected_assets": [
            {"ticker": "GC=F", "direction": "up", "magnitude": 0.5, "reason": "Safe haven demand", "asset_class": "commodity"},
            {"ticker": "SPY", "direction": "down", "magnitude": 0.3, "reason": "General market risk", "asset_class": "equity"}
        ],
        "escalation_likelihood": 0.5,
        "analyst_note": "Rule-based fallback scoring applied."
    }

async def score_conflict_event(event_data: dict) -> dict:
    """
    Submit a conflict event to NVIDIA NIM Llama 3.1 405B for risk scoring.
    """
    if not settings.NVIDIA_API_KEY or "nvapi-" not in settings.NVIDIA_API_KEY:
        logger.warning("NVIDIA API key not set, using fallback scoring")
        return rule_based_fallback_score(event_data)

    user_prompt = f"""Analyze this conflict event and output the risk JSON:

Title: {event_data.get('title')}
Source: {event_data.get('source')}
Country: {event_data.get('country_name')} ({event_data.get('country_code')})
Date: {event_data.get('event_date')}
Description: {event_data.get('description', '')[:500]}
Raw Data: {event_data.get('raw_data', {})}"""

    for model in [settings.NVIDIA_MODEL, settings.NVIDIA_FALLBACK_MODEL]:
        try:
            # Using synchronous client inside async wrapper for now as openai SDK uses sync calls by default.
            # In production, use AsyncOpenAI
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                max_tokens=1024,
                response_format={"type": "json_object"}
            )
            raw = response.choices[0].message.content
            return json.loads(raw)
        except Exception as e:
            logger.warning(f"NVIDIA NIM model {model} failed: {e}, trying fallback")
            continue

    return rule_based_fallback_score(event_data)
