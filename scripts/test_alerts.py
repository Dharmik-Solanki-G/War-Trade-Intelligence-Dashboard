import httpx
import asyncio
from loguru import logger

async def test_n8n_webhook():
    webhook_url = "http://localhost:5678/webhook-test/trade-alert"
    
    test_payload = {
        "title": "Severe Escalation in Middle East",
        "risk_score": 95,
        "affected_assets": [
            {"ticker": "GC=F", "direction": "up", "magnitude": 0.9},
            {"ticker": "OIL", "direction": "up", "magnitude": 0.8},
            {"ticker": "SPY", "direction": "down", "magnitude": 0.7}
        ]
    }
    
    logger.info(f"Triggering n8n webhook at {webhook_url}...")
    
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(webhook_url, json=test_payload)
            if resp.status_code == 200:
                logger.success("Webhook triggered successfully!")
            else:
                logger.warning(f"Webhook returned {resp.status_code}. Make sure n8n is in 'execution' or 'test' mode.")
    except Exception as e:
        logger.error(f"Failed to trigger webhook: {e}")

if __name__ == "__main__":
    asyncio.run(test_n8n_webhook())
