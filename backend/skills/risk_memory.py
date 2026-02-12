

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class RiskHistoryStats:
    token: str
    count: int
    avg_risk: float
    last_risk: float
    trend: float  # last - first over the window


class RiskMemory:
    """
    Stores historical risk data per token for:
      - trend detection
      - decay logic later
      - performance analysis correlation
    """

    def __init__(self, max_history: int = 50):
        self.max_history = max_history
        self._history: Dict[str, List[Dict[str, Any]]] = {}

    def update(self, token: str, risk_data: Dict[str, Any]) -> None:
        if token not in self._history:
            self._history[token] = []

        self._history[token].append(risk_data)

        # cap history
        if len(self._history[token]) > self.max_history:
            self._history[token] = self._history[token][-self.max_history :]

    def get_history(self, token: str) -> List[Dict[str, Any]]:
        return self._history.get(token, [])

    def last(self, token: str) -> Optional[Dict[str, Any]]:
        h = self.get_history(token)
        return h[-1] if h else None

    def average_risk(self, token: str, window: int = 10) -> float:
        h = self.get_history(token)
        if not h:
            return 0.0
        recent = h[-window:]
        vals = [float(x.get("composite_risk_score", 0.0)) for x in recent]
        return sum(vals) / len(vals) if vals else 0.0

    def stats(self, token: str, window: int = 10) -> RiskHistoryStats:
        h = self.get_history(token)
        if not h:
            return RiskHistoryStats(token=token, count=0, avg_risk=0.0, last_risk=0.0, trend=0.0)

        recent = h[-window:]
        vals = [float(x.get("composite_risk_score", 0.0)) for x in recent]

        avg = sum(vals) / len(vals) if vals else 0.0
        last = vals[-1] if vals else 0.0
        trend = (vals[-1] - vals[0]) if len(vals) >= 2 else 0.0

        return RiskHistoryStats(token=token, count=len(recent), avg_risk=avg, last_risk=last, trend=trend)

    def clear(self, token: str) -> None:
        self._history.pop(token, None)

    def snapshot(self) -> Dict[str, int]:
        """Debug helper: token -> count of stored records."""
        return {k: len(v) for k, v in self._history.items()}