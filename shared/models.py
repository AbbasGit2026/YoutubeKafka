"""
Shared data models for the YouTube-like watch event system.
"""
from dataclasses import dataclass, asdict
from typing import Optional
import json
import time
import uuid


@dataclass
class WatchEvent:
    """
    Represents a single 'user watched video' event.
    Produced by users, consumed by the aggregator.
    """
    event_id: str
    user_id: str
    video_id: str
    channel_id: str
    category: str           # e.g. "music", "gaming", "education"
    watch_duration_sec: int # how long the user watched (seconds)
    video_duration_sec: int # full length of the video
    timestamp: float        # unix epoch
    country: str            # user's country code

    @property
    def watch_percentage(self) -> float:
        if self.video_duration_sec == 0:
            return 0.0
        return round(self.watch_duration_sec / self.video_duration_sec * 100, 2)

    def to_json(self) -> str:
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, raw: str | bytes) -> "WatchEvent":
        data = json.loads(raw)
        return cls(**data)

    @classmethod
    def generate(cls, user_id: str, video_pool: list[dict]) -> "WatchEvent":
        """Factory: build a realistic random watch event."""
        import random
        video = random.choice(video_pool)
        duration = video["duration_sec"]
        # Users typically drop off before the end — skew toward partial watches
        watch_sec = int(random.betavariate(2, 3) * duration)
        watch_sec = max(5, watch_sec)   # at least 5 seconds

        return cls(
            event_id=str(uuid.uuid4()),
            user_id=user_id,
            video_id=video["id"],
            channel_id=video["channel_id"],
            category=video["category"],
            watch_duration_sec=watch_sec,
            video_duration_sec=duration,
            timestamp=time.time(),
            country=random.choice([
                "US", "IN", "BR", "GB", "DE",
                "JP", "KR", "FR", "CA", "AU",
            ]),
        )


# ── Static fixture data ───────────────────────────────────────────────

SAMPLE_VIDEOS = [
    {"id": "v_abc001", "channel_id": "ch_mkbhd",   "category": "tech",      "duration_sec": 720},
    {"id": "v_abc002", "channel_id": "ch_mkbhd",   "category": "tech",      "duration_sec": 480},
    {"id": "v_abc003", "channel_id": "ch_veritasium","category": "science",  "duration_sec": 1200},
    {"id": "v_abc004", "channel_id": "ch_veritasium","category": "science",  "duration_sec": 900},
    {"id": "v_abc005", "channel_id": "ch_linus",    "category": "tech",      "duration_sec": 600},
    {"id": "v_abc006", "channel_id": "ch_pewdiepie", "category": "gaming",   "duration_sec": 1800},
    {"id": "v_abc007", "channel_id": "ch_lofi",     "category": "music",     "duration_sec": 3600},
    {"id": "v_abc008", "channel_id": "ch_kurzgesagt","category": "education","duration_sec": 840},
    {"id": "v_abc009", "channel_id": "ch_kurzgesagt","category": "education","duration_sec": 720},
    {"id": "v_abc010", "channel_id": "ch_cocomelon","category": "kids",      "duration_sec": 240},
    {"id": "v_abc011", "channel_id": "ch_mrbeast",  "category": "entertainment","duration_sec": 900},
    {"id": "v_abc012", "channel_id": "ch_mrbeast",  "category": "entertainment","duration_sec": 1100},
]
