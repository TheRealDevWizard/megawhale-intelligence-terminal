
# backend/skills/risk_watchlist.py

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional


@dataclass
class WatchItem:
    token: str
    list_type: str  # "black" | "grey"
    reason: str
    created_at: datetime
    last_updated_at: datetime
    risk_score: float
    rug_probability: float


class RiskWatchlist:
    """
    Maintains:
      - blacklist: tokens that should always be rejected
      - greylist: tokens that should be treated with extra caution / require more scans

    Stores reasons and timestamps for UI + telemetry.
    """

    def __init__(
        self,
        *,
        grey_risk_threshold: float = 7.0,
        black_rug_threshold: float = 0.60,
        black_risk_threshold: float = 9.0,
    ):
        self.grey_risk_threshold = grey_risk_threshold
        self.black_rug_threshold = black_rug_threshold
        self.black_risk_threshold = black_risk_threshold

        self._items: Dict[str, WatchItem] = {}

    def update_lists(self, token: str, risk_score: float, rug_probability: float) -> None:
        now = datetime.utcnow()

        risk_score = float(risk_score)
        rug_probability = float(rug_probability)

        # Determine list type
        list_type: Optional[str] = None
        reason = ""

        if rug_probability >= self.black_rug_threshold or risk_score >= self.black_risk_threshold:
            list_type = "black"
            reason = "High rug probability or extreme composite risk."
        elif risk_score >= self.grey_risk_threshold:
            list_type = "grey"
            reason = "Elevated composite risk; requires caution and more stability scans."

        if not list_type:
            # If previously listed, keep it but allow clearing later explicitly
            return

        existing = self._items.get(token)
        if not existing:
            self._items[token] = WatchItem(
                token=token,
                list_type=list_type,
                reason=reason,
                created_at=now,
                last_updated_at=now,
                risk_score=risk_score,
                rug_probability=rug_probability,
            )
        else:
            # escalate grey->black if needed
            if existing.list_type == "grey" and list_type == "black":
                existing.list_type = "black"
                existing.reason = reason

            existing.last_updated_at = now
            existing.risk_score = risk_score
            existing.rug_probability = rug_probability

    def is_blacklisted(self, token: str) -> bool:
        item = self._items.get(token)
        return bool(item and item.list_type == "black")

    def is_greylisted(self, token: str) -> bool:
        item = self._items.get(token)
        return bool(item and item.list_type == "grey")
    
    def list_type(self, token: str) -> Optional[str]:
        item = self._items.get(token)
        return item.list_type if item else None


    def reason(self, token: str) -> Optional[str]:
        item = self._items.get(token)
        return item.reason if item else None

    def clear(self, token: str) -> None:
        self._items.pop(token, None)

    def snapshot(self) -> Dict[str, Dict[str, str]]:
        """For dashboard display."""
        out: Dict[str, Dict[str, str]] = {}
        for token, item in self._items.items():
            out[token] = {
                "list_type": item.list_type,
                "reason": item.reason,
                "created_at": item.created_at.isoformat(),
                "last_updated_at": item.last_updated_at.isoformat(),
            }
        return out