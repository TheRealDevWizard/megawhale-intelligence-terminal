

import aiohttp
import asyncio
from datetime import datetime
from skills.momentum_memory import MomentumMemory


DEX_API_BASE = "https://api.dexscreener.com/latest/dex"


class MomentumEngine:

    def __init__(self):
        self.chains = ["ethereum", "bsc"]
        self.min_liquidity = 30000
        self.min_volume = 20000
        self.memory = MomentumMemory()

    # -------------------------
    # Fetch Data
    # -------------------------

    async def fetch_pairs(self):

        async with aiohttp.ClientSession() as session:
            async with session.get(f"{DEX_API_BASE}/pairs") as response:
                data = await response.json()
                return data.get("pairs", [])

    # -------------------------
    # Hybrid Filtering
    # -------------------------

    def filter_pairs(self, pairs):

        filtered = []

        for pair in pairs:

            if pair["chainId"] not in self.chains:
                continue

            liquidity = float(pair.get("liquidity", {}).get("usd", 0))
            volume = float(pair.get("volume", {}).get("h24", 0))

            if liquidity < self.min_liquidity:
                continue

            if volume < self.min_volume:
                continue

            filtered.append(pair)

        return filtered

    # -------------------------
    # Score With Delta Tracking
    # -------------------------

    def score_pair(self, pair):

        pair_address = pair.get("pairAddress")
        liquidity = float(pair.get("liquidity", {}).get("usd", 0))
        volume = float(pair.get("volume", {}).get("h24", 0))
        price_change = float(pair.get("priceChange", {}).get("h1", 0))

        previous = self.memory.get_previous(pair_address)

        liquidity_growth = 0
        volume_growth = 0

        if previous:
            liquidity_growth = liquidity - previous["liquidity"]
            volume_growth = volume - previous["volume"]

        # Normalize
        liquidity_score = min(liquidity / 100000, 10)
        liquidity_growth_score = min(liquidity_growth / 20000, 10)

        volume_score = min(volume / 50000, 10)
        volume_growth_score = min(volume_growth / 20000, 10)

        price_velocity_score = min(abs(price_change) / 5, 10)

        buy_sell_imbalance = self._estimate_imbalance(pair)

        age_factor = self._calculate_age_factor(pair)

        momentum_score = (
            liquidity_score * 0.20 +
            liquidity_growth_score * 0.15 +
            volume_score * 0.20 +
            volume_growth_score * 0.15 +
            price_velocity_score * 0.15 +
            buy_sell_imbalance * 0.10 +
            age_factor * 0.05
        )

        # Update memory
        self.memory.update(pair_address, {
            "liquidity": liquidity,
            "volume": volume
        })

        return {
            "liquidity_score": liquidity_score,
            "liquidity_growth_score": liquidity_growth_score,
            "volume_score": volume_score,
            "volume_growth_score": volume_growth_score,
            "price_velocity_score": price_velocity_score,
            "buy_sell_imbalance": buy_sell_imbalance,
            "age_factor": age_factor,
            "momentum_score": momentum_score
        }

    # -------------------------
    # Buy/Sell Imbalance Estimate
    # -------------------------

    def _estimate_imbalance(self, pair):

        # DexScreener gives txns in m5, h1, etc.
        txns = pair.get("txns", {}).get("h1", {})

        buys = txns.get("buys", 0)
        sells = txns.get("sells", 0)

        if buys + sells == 0:
            return 5

        ratio = buys / (buys + sells)

        return min(ratio * 10, 10)

    # -------------------------
    # Age Detection
    # -------------------------

    def _calculate_age_factor(self, pair):

        created_at = pair.get("pairCreatedAt")

        if not created_at:
            return 5

        age_minutes = (datetime.utcnow().timestamp() * 1000 - created_at) / 60000

        if age_minutes < 30:
            return 9
        if age_minutes < 120:
            return 7
        if age_minutes < 360:
            return 5

        return 3