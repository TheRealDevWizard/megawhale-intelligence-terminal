from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List

from backend.config.settings import settings
from backend.skills.dexscreener_client import DexPair


@dataclass
class MomentumCandidate:
    symbol: str
    chain: str
    pair_address: str
    score: float
    liquidity_usd: float
    volume_h24: float
    age_minutes: float
    price_change_h1: float
    url: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class MomentumEngine:
    """
    Filters + scores DexPair objects into trade/research candidates.
    Keep it deterministic and dependency-light.
    """

    def filter_and_score(self, pairs: List[DexPair]):
        out: List[MomentumCandidate] = []
        rejects = {"liq": 0, "vol": 0, "age": 0}
        seen = 0

        for p in pairs:
            seen += 1
            age = float(p.age_minutes) if p.age_minutes is not None else 999999.0

            # Hard filters from settings (.env)
            if p.liquidity_usd < settings.min_liquidity_usd:
                rejects["liq"] += 1
                continue
            if p.volume_h24 < settings.min_volume_h24_usd:
                rejects["vol"] += 1
                continue
            if age > settings.new_pair_max_age_minutes:
                rejects["age"] += 1
                continue

            # Score: volume impulse + price impulse - age penalty
            score = (
                (p.volume_h24 / 100000.0)
                + (abs(p.price_change_h1) / 10.0)
                - (age / 120.0)
            )

            out.append(
                MomentumCandidate(
                    symbol=p.base_symbol or "UNKNOWN",
                    chain=p.chain_id,
                    pair_address=p.pair_address,
                    score=float(score),
                    liquidity_usd=p.liquidity_usd,
                    volume_h24=p.volume_h24,
                    age_minutes=age,
                    price_change_h1=p.price_change_h1,
                    url=p.url or "",
                )
            )
            
        out.sort(key=lambda x: x.score, reverse=True)
        return out[:30], {"seen": seen, "rejects": rejects, "passed": len(out)}