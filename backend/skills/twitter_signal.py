
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, DefaultDict, Dict, List, Optional


TICKER_RE = re.compile(r"\$[A-Za-z0-9]{2,15}")
# EVM address pattern (basic)
EVM_ADDR_RE = re.compile(r"\b0x[a-fA-F0-9]{40}\b")


@dataclass
class TweetMention:
    timestamp: datetime
    author: str
    text: str
    likes: int = 0
    reposts: int = 0
    replies: int = 0
    views: int = 0
    tweet_id: Optional[str] = None


class TwitterSignalProcessor:
    """
    Tracks token mentions from Twitter/X-like content.

    This module does NOT scrape; it processes tweet objects you provide
    (from API, export, webhook, etc.). It computes structured features:
    - mention velocity
    - engagement score
    - basic authority proxy (placeholder)
    - message clustering inputs for AI
    """

    def __init__(self):
        self.mentions: DefaultDict[str, List[TweetMention]] = defaultdict(list)

    # ---------- ingestion ----------

    def process_tweet(
        self,
        *,
        text: str,
        author: str,
        timestamp: Optional[datetime] = None,
        likes: int = 0,
        reposts: int = 0,
        replies: int = 0,
        views: int = 0,
        tweet_id: Optional[str] = None,
    ) -> List[str]:
        ts = timestamp or datetime.utcnow()
        tokens = self.extract_tokens(text)

        mention = TweetMention(
            timestamp=ts,
            author=author,
            text=text,
            likes=likes,
            reposts=reposts,
            replies=replies,
            views=views,
            tweet_id=tweet_id,
        )

        for t in tokens:
            self.mentions[t].append(mention)

        return tokens

    # ---------- extraction ----------

    def extract_tokens(self, text: str) -> List[str]:
        # e.g. $PEPE, $WIF
        tickers = [m.group(0).upper() for m in TICKER_RE.finditer(text)]
        # contract addresses appear often; store separately with prefix
        addrs = [m.group(0) for m in EVM_ADDR_RE.finditer(text)]
        # Normalize address tokens
        addr_tokens = [f"ADDR:{a.lower()}" for a in addrs]
        return list(dict.fromkeys(tickers + addr_tokens))  # unique preserving order

    # ---------- scoring ----------

    def get_mentions_in_window(self, token: str, window_minutes: int = 10) -> List[TweetMention]:
        now = datetime.utcnow()
        cutoff = now - timedelta(minutes=window_minutes)
        return [m for m in self.mentions.get(token, []) if m.timestamp >= cutoff]

    def velocity_score(self, token: str, window_minutes: int = 10) -> float:
        """
        Velocity: how many mentions in last window.
        Scaled to 0..10.
        """
        c = len(self.get_mentions_in_window(token, window_minutes))
        return min(c / 5.0, 10.0)  # 5 mentions => 1.0, 50 mentions => 10.0

    def engagement_score(self, token: str, window_minutes: int = 30) -> float:
        """
        Engagement: weighted sum of likes/reposts/replies/views in window.
        Scaled to 0..10.
        """
        mentions = self.get_mentions_in_window(token, window_minutes)
        if not mentions:
            return 0.0

        raw = 0.0
        for m in mentions:
            raw += (m.likes * 1.0) + (m.reposts * 2.0) + (m.replies * 1.5) + (m.views * 0.001)

        # normalize: tune later with telemetry
        return max(0.0, min(raw / 200.0, 10.0))

    def authority_score(self, token: str, window_minutes: int = 60) -> float:
        """
        Placeholder for authority. Later: author reputation, follower count,
        verified status, historical accuracy, etc.
        """
        mentions = self.get_mentions_in_window(token, window_minutes)
        if not mentions:
            return 0.0
        # Simple proxy: more unique authors = better
        uniq = len({m.author for m in mentions})
        return max(0.0, min(uniq / 5.0, 10.0))

    def build_signal_profile(self, token: str) -> Dict[str, Any]:
        v = self.velocity_score(token)
        e = self.engagement_score(token)
        a = self.authority_score(token)

        # Basic structured signal score (0..10)
        signal_score = (v * 0.4) + (e * 0.35) + (a * 0.25)

        return {
            "token": token,
            "source": "twitter",
            "mention_velocity": v,
            "engagement_score": e,
            "authority_score": a,
            "signal_score": max(0.0, min(signal_score, 10.0)),
        }

    def get_recent_texts(self, token: str, limit: int = 25) -> List[str]:
        mentions = self.mentions.get(token, [])
        mentions = sorted(mentions, key=lambda m: m.timestamp, reverse=True)[:limit]
        return [m.text for m in mentions]