"""Create a synthetic-only SQLite fixture for public-prior builder tests."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path


SCHEMA = """
CREATE TABLE exchanges (
  id INTEGER PRIMARY KEY,
  her_timestamp TEXT NOT NULL
);
CREATE TABLE annotations (
  exchange_id INTEGER PRIMARY KEY,
  trigger_type TEXT,
  persona_used TEXT,
  immediate_outcome TEXT,
  forty_eight_h_behavior TEXT
);
"""


def create_synthetic_db(path: Path) -> None:
    """Write deterministic, invented-only observations for privacy tests."""
    connection = sqlite3.connect(path)
    try:
        connection.executescript(SCHEMA)
        timestamp = datetime(2030, 1, 1, tzinfo=timezone.utc)
        exchange_id = 1

        def add_pair(candidate_persona: str, outcome: str, behavior: str) -> None:
            nonlocal exchange_id, timestamp
            rows = (
                ("非情绪性日常", "理想女儿", "topic_closed", "silence"),
                ("控制攻势", candidate_persona, outcome, behavior),
            )
            for trigger, persona, immediate, follow_up in rows:
                connection.execute(
                    "INSERT INTO exchanges (id, her_timestamp) VALUES (?, ?)",
                    (exchange_id, timestamp.isoformat()),
                )
                connection.execute(
                    """INSERT INTO annotations
                    (exchange_id, trigger_type, persona_used, immediate_outcome, forty_eight_h_behavior)
                    VALUES (?, ?, ?, ?, ?)""",
                    (exchange_id, trigger, persona, immediate, follow_up),
                )
                exchange_id += 1
                timestamp += timedelta(hours=1)

        for _ in range(25):
            add_pair("工作牛马", "deescalated", "warm_shift")
        for _ in range(10):
            add_pair("心理师", "escalated", "new_offensive")
        connection.commit()
    finally:
        connection.close()
