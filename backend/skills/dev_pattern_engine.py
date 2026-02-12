

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Tuple


@dataclass
class PatternStats:
    count: int
    avg_risk: float


class DeveloperPatternEngine:
    """
    Behavioral fingerprinting via launch/market structure patterns.

    This DOES NOT identify a real developer wallet.
    It only learns repeated structural patterns across tokens/pairs, such as:
      - extremely new + low liquidity + high volatility
      - repeated imbalance + suspicious volume/liquidity ratios

    Used to slightly increase risk when we've seen the same suspicious pattern many times.
    """

    def __init__(self):
        # fingerprint -> PatternStats
        self._patterns: Dict[Tuple[int, int, int, int], PatternStats] = {}

    def fingerprint(self, structured_risk: Dict[str, Any]) -> Tuple[int, int, int, int]:
        """
        Convert structured risk dimensions into a coarse discrete fingerprint.
        """
        age = int(round(float(structured_risk.get("age_risk", 5))))
        liq = int(round(float(structured_risk.get("liquidity_risk", 5))))
        vol = int(round(float(structured_risk.get("volatility_risk", 5))))
        txn = int(round(float(structured_risk.get("txn_risk", 5))))
        # clamp to 0..10, then bucket to reduce noise
        age = max(0, min(age, 10))
        liq = max(0, min(liq, 10))
        vol = max(0, min(vol, 10))
        txn = max(0, min(txn, 10))
        return (age, liq, vol, txn)

    def update(self, token: str, structured_risk: Dict[str, Any]) -> None:
        fp = self.fingerprint(structured_risk)

        risk = float(structured_risk.get("composite_risk_score", 5.0))
        risk = max(0.0, min(risk, 10.0))

        stats = self._patterns.get(fp)
        if not stats:
            self._patterns[fp] = PatternStats(count=1, avg_risk=risk)
            return

        # running average update
        new_count = stats.count + 1
        new_avg = (stats.avg_risk * stats.count + risk) / new_count
        self._patterns[fp] = PatternStats(count=new_count, avg_risk=new_avg)

    def pattern_risk_multiplier(self, structured_risk: Dict[str, Any]) -> float:
        """
        Returns a multiplier in [1.0, 1.5] depending on how often this pattern repeats.
        """
        fp = self.fingerprint(structured_risk)
        stats = self._patterns.get(fp)
        if not stats:
            return 1.0

        # If we've seen the exact same structural pattern many times,
        # it's likely a repeated "launch template" (often riskier).
        if stats.count >= 25:
            return 1.35
        if stats.count >= 10:
            return 1.20
        if stats.count >= 5:
            return 1.10

        return 1.0

    def snapshot(self) -> Dict[str, Dict[str, float]]:
        """
        Debug helper for dashboard.
        """
        out: Dict[str, Dict[str, float]] = {}
        for fp, stats in self._patterns.items():
            out[str(fp)] = {"count": float(stats.count), "avg_risk": float(stats.avg_risk)}
        return out