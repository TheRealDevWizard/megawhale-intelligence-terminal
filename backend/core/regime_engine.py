
# core/regime_engine.py

import aiohttp
from openai import OpenAI
import os


class MarketRegimeEngine:

    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    # -------------------------
    # Public Entry
    # -------------------------

    async def evaluate_regime(self):

        structured = await self._get_structured_metrics()

        ai_overlay = self._ai_regime_analysis(structured)

        final = self._combine_structured_and_ai(structured, ai_overlay)

        return final

    # -------------------------
    # Structured Metrics
    # -------------------------

    async def _get_structured_metrics(self):

        async with aiohttp.ClientSession() as session:

            # CoinGecko public API
            async with session.get(
                "https://api.coingecko.com/api/v3/global"
            ) as response:
                global_data = await response.json()

            async with session.get(
                "https://api.coingecko.com/api/v3/coins/bitcoin"
            ) as response:
                btc_data = await response.json()

            async with session.get(
                "https://api.coingecko.com/api/v3/coins/ethereum"
            ) as response:
                eth_data = await response.json()

        btc_24h = btc_data["market_data"]["price_change_percentage_24h"]
        eth_24h = eth_data["market_data"]["price_change_percentage_24h"]

        dominance = global_data["data"]["market_cap_percentage"]["btc"]
        total_volume = global_data["data"]["total_volume"]["usd"]

        volatility_proxy = abs(btc_24h) + abs(eth_24h)

        return {
            "btc_24h": btc_24h,
            "eth_24h": eth_24h,
            "btc_dominance": dominance,
            "total_volume": total_volume,
            "volatility_proxy": volatility_proxy
        }

    # -------------------------
    # AI Overlay
    # -------------------------

    def _ai_regime_analysis(self, structured):

        prompt = f"""
You are a macro crypto strategist.

Given the following market data:

{structured}

Classify the market regime as one of:
BULL, BEAR, CHOP, EXPANSION, RISK_OFF

Also provide:
- regime_score (0-10)
- risk_multiplier (0.5-1.5)
- aggression_bias (0.5-1.5)

Return JSON only.
"""

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2
        )

        return eval(response.choices[0].message.content)

    # -------------------------
    # Combine Logic
    # -------------------------

    def _combine_structured_and_ai(self, structured, ai):

        regime = ai["regime"]
        regime_score = ai["regime_score"]
        risk_multiplier = ai["risk_multiplier"]
        aggression_bias = ai["aggression_bias"]

        # Add structured sanity checks
        if structured["volatility_proxy"] < 2:
            regime = "CHOP"
            risk_multiplier *= 0.8

        return {
            "regime": regime,
            "regime_score": regime_score,
            "risk_multiplier": risk_multiplier,
            "aggression_bias": aggression_bias
        }