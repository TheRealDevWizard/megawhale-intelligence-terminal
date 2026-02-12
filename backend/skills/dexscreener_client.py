
# backend/skills/dexscreener_client.py

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import aiohttp
import asyncio


DEX_BASE = "https://api.dexscreener.com/latest"


@dataclass
class DexPair:
    chain_id: str
    dex_id: str
    pair_address: str
    base_symbol: str
    quote_symbol: str
    price_usd: Optional[float]
    liquidity_usd: float
    volume_h24: float
    volume_h1: float
    price_change_h1: float
    age_minutes: Optional[float]
    url: Optional[str]
    raw: Dict[str, Any]


class DexScreenerClient:
    """
    Very small, safe client for DexScreener public API.
    Includes a basic rate limiter + normalization into DexPair.
    """

    def __init__(self, min_interval_sec: float = 1.2, timeout_sec: float = 12.0):
        self.min_interval_sec = min_interval_sec
        self.timeout_sec = timeout_sec
        self._last_call = 0.0
        
    async def _throttle(self):
        now = time.time()
        elapsed = now - self._last_call
        if elapsed < self.min_interval_sec:
            await asyncio.sleep(self.min_interval_sec - elapsed)
        self._last_call = time.time()

    async def get_pairs_by_chain(self, chain: str) -> List[DexPair]:
        """
        DexScreener has endpoints that vary; we’ll use the search endpoint to keep it stable:
          /latest/dex/search?q=<query>
        For chain-specific, we query common chain keywords and filter on chainId.
        """
        # Use a broad query that returns active pairs; we filter by chainId
        return await self.search_pairs(query="USD", chain=chain)

    async def search_pairs(self, query: str, chain: Optional[str] = None) -> List[DexPair]:
        await self._throttle()

        url = f"{DEX_BASE}/dex/search"
        params = {"q": query}

        timeout = aiohttp.ClientTimeout(total=self.timeout_sec)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, params=params) as resp:
                resp.raise_for_status()
                data = await resp.json()

        pairs = data.get("pairs", []) or []
        out: List[DexPair] = []
        for p in pairs:
            try:
                chain_id = str(p.get("chainId") or "")
                if chain and chain_id.lower() not in (chain.lower(),):
                    continue

                dex_id = str(p.get("dexId") or "")
                pair_address = str(p.get("pairAddress") or "")
                base = p.get("baseToken") or {}
                quote = p.get("quoteToken") or {}

                base_symbol = str(base.get("symbol") or "")
                quote_symbol = str(quote.get("symbol") or "")

                price_usd = p.get("priceUsd")
                price_usd_f = float(price_usd) if price_usd is not None else None

                liq = p.get("liquidity") or {}
                liquidity_usd = float(liq.get("usd") or 0.0)

                vol = p.get("volume") or {}
                volume_h24 = float(vol.get("h24") or 0.0)
                volume_h1 = float(vol.get("h1") or 0.0)

                pc = p.get("priceChange") or {}
                price_change_h1 = float(pc.get("h1") or 0.0)

                # DexScreener sometimes includes pairCreatedAt (ms)
                created_ms = p.get("pairCreatedAt")
                age_minutes = None
                if created_ms:
                    age_minutes = (time.time() * 1000 - float(created_ms)) / 60000.0

                out.append(
                    DexPair(
                        chain_id=chain_id,
                        dex_id=dex_id,
                        pair_address=pair_address,
                        base_symbol=base_symbol,
                        quote_symbol=quote_symbol,
                        price_usd=price_usd_f,
                        liquidity_usd=liquidity_usd,
                        volume_h24=volume_h24,
                        volume_h1=volume_h1,
                        price_change_h1=price_change_h1,
                        age_minutes=age_minutes,
                        url=p.get("url"),
                        raw=p,
                    )
                )
            except Exception:
                # never break the loop on one bad pair
                continue

        return out