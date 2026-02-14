from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Tuple

from backend.skills.dexscreener_client import DexPair


@dataclass
class MomentumCandidate:
    symbol: str
    chain: str
    pair_address: str
    score: float
    liquidity_usd: float
    volume_h24: float
    volume_h1: float
    age_minutes: float
    price_change_h1: float
    url: str
    vol_liq_ratio: float

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class MomentumEngine:
    """
    Scores DexPair objects into research/trade candidates.

    IMPORTANT:
      - Do NOT age-filter here.
      - The DexScreenerClient.pull_trade_universe() already curates:
            (new pairs within window) OR (legacy symbols)
      - This class should only rank/score what it's given.
    """

    def filter_and_score(self, pairs: List[DexPair], limit: int = 30) -> Tuple[List[MomentumCandidate], Dict[str, Any]]:
        out: List[MomentumCandidate] = []
        seen = 0

        for p in pairs:
            seen += 1
            age = float(p.age_minutes) if p.age_minutes is not None else 9e12

            liq = float(p.liquidity_usd or 0.0)
            v24 = float(p.volume_h24 or 0.0)
            v1 = float(p.volume_h1 or 0.0)
            pc1 = float(p.price_change_h1 or 0.0)

            # ratio features (safe)
            vol_liq = (v24 / max(liq, 1.0))
            vol1_liq = (v1 / max(liq, 1.0))

            # scoring:
            # - prefer higher volume/liquidity
            # - reward recent activity (h1)
            # - mild reward for volatility/impulse
            # - small age penalty (but NOT a hard cutoff)
            score = (
                (v24 / 50_000.0)               # 20k-200k gives nice spread
                + (v1 / 10_000.0)              # near-term activity
                + (abs(pc1) / 5.0)             # price impulse
                + (vol_liq * 10.0)             # efficiency
                + (vol1_liq * 25.0)            # “burst”
                - (age / 20_000.0)             # very soft penalty (~1pt per 2 weeks)
            )

            out.append(
                MomentumCandidate(
                    symbol=p.base_symbol or "UNKNOWN",
                    chain=p.chain_id,
                    pair_address=p.pair_address,
                    score=float(score),
                    liquidity_usd=liq,
                    volume_h24=v24,
                    volume_h1=v1,
                    age_minutes=age,
                    price_change_h1=pc1,
                    url=p.url or "",
                    vol_liq_ratio=float(vol_liq),
                )
            )

        out.sort(key=lambda x: x.score, reverse=True)

        stats = {
            "seen": seen,
            "passed": len(out),
            "returned": min(int(limit), len(out)),
        }
        return out[: int(limit)], stats
