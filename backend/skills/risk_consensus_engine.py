

from __future__ import annotations

from dataclasses import dataclass
from collections import deque
from typing import Deque, Dict, List, Optional


@dataclass
class ConsensusResult:
    token: str
    stable: bool
    scans_required: int
    threshold: float
    recent_scores: List[float]
    avg_recent: float
    trend: float  # last - first (positive trend = getting riskier)


class RiskConsensusEngine:
    """
    Multi-scan consensus gate.

    Stores recent composite risk scores per token and determines whether
    risk has remained below a threshold across N consecutive scans.

    This prevents one-scan hype and enforces stability.
    """

    def __init__(self, scans_required: int = 3, threshold: float = 6.0, max_history: int = 20):
        self.scans_required = scans_required
        self.threshold = threshold
        self.max_history = max_history
        self._history: Dict[str, Deque[float]] = {}

    def record(self, token: str, composite_risk_score: float) -> ConsensusResult:
        if token not in self._history:
            self._history[token] = deque(maxlen=self.max_history)

        self._history[token].append(float(composite_risk_score))

        recent = self.get_recent(token, n=self.scans_required)
        stable = len(recent) == self.scans_required and all(s < self.threshold for s in recent)

        avg_recent = sum(recent) / len(recent) if recent else 0.0
        trend = (recent[-1] - recent[0]) if len(recent) >= 2 else 0.0

        return ConsensusResult(
            token=token,
            stable=stable,
            scans_required=self.scans_required,
            threshold=self.threshold,
            recent_scores=recent,
            avg_recent=avg_recent,
            trend=trend,
        )

    def is_stable(self, token: str) -> bool:
        recent = self.get_recent(token, n=self.scans_required)
        return len(recent) == self.scans_required and all(s < self.threshold for s in recent)

    def get_recent(self, token: str, n: int = 3) -> List[float]:
        if token not in self._history:
            return []
        h = list(self._history[token])
        return h[-n:]

    def clear(self, token: str) -> None:
        self._history.pop(token, None)

    def snapshot(self) -> Dict[str, List[float]]:
        """Debug/telemetry helper: return all histories as lists."""
        return {k: list(v) for k, v in self._history.items()}