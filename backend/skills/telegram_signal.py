
import re
from collections import defaultdict
from datetime import datetime


class TelegramSignalProcessor:

    def __init__(self):
        self.mentions = defaultdict(list)

    def process_message(self, text, channel_name):

        tokens = self._extract_tokens(text)

        for token in tokens:
            self.mentions[token].append({
                "timestamp": datetime.utcnow(),
                "channel": channel_name,
                "text": text
            })

    def get_velocity_score(self, token, window_minutes=5):

        now = datetime.utcnow()
        relevant = [
            m for m in self.mentions[token]
            if (now - m["timestamp"]).seconds < window_minutes * 60
        ]

        return min(len(relevant) / 10, 10)

    def _extract_tokens(self, text):
        return re.findall(r"\$[A-Za-z0-9]+", text)