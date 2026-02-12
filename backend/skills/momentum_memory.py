

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass
class PairSnapshot:
    timestamp: datetime
    liquidity_usd: float
    volume_h24: float
    price_usd: Optional[float] = None
    price_change_h1: Optional[float] = None
    buys_h1: Optional[int] = None
    sells_h1: Optional[int] = None


class MomentumMemory:
    """
    Keeps the last seen market snapshot per pair.

    Used to calculate deltas (growth/acceleration) across scans.
    """

    def __init__(self):
        self._snapshots: Dict[str, PairSnapshot] = {}

    def update(self, pair_key: str, snapshot: PairSnapshot) -> None:
        self._snapshots[pair_key] = snapshot

    def get(self, pair_key: str) -> Optional[PairSnapshot]:
        return self._snapshots.get(pair_key)
    
    def get_previous(self, pair_key: str) -> Optional[PairSnapshot]:
        """Alias for get(), more explicit in some contexts."""
        return self.get(pair_key)

    def has(self, pair_key: str) -> bool:
        return pair_key in self._snapshots

    def remove(self, pair_key: str) -> None:
        self._snapshots.pop(pair_key, None)

    def snapshot_dict(self) -> Dict[str, Dict[str, Any]]:
        """Debug helper."""
        return {k: asdict(v) for k, v in self._snapshots.items()}