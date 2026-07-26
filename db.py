"""SQLite persistence for the single demo learner profile.

One row keyed by learner_id (default 'demo_user'). JSON blobs for the list/dict
fields keep it dead simple -- no migrations, no ORM, fine for a hackathon.
"""
import json
import sqlite3
import datetime
from pathlib import Path

from schemas import CONCEPTS

DB_PATH = Path(__file__).parent / "profiles.db"


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with _conn() as c:
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS learner_profile (
                learner_id        TEXT PRIMARY KEY,
                avoidance_history TEXT NOT NULL DEFAULT '[]',
                weak_concepts     TEXT NOT NULL DEFAULT '{}',
                streak_count      INTEGER NOT NULL DEFAULT 0,
                last_completed_at TEXT,
                current_task      TEXT
            )
            """
        )


def _default_weak_concepts():
    return {concept: 0.5 for concept in CONCEPTS}


def get_profile(learner_id="demo_user"):
    with _conn() as c:
        row = c.execute(
            "SELECT * FROM learner_profile WHERE learner_id = ?", (learner_id,)
        ).fetchone()
    if row is None:
        return create_profile(learner_id)
    return {
        "learner_id": row["learner_id"],
        "avoidance_history": json.loads(row["avoidance_history"]),
        "weak_concepts": json.loads(row["weak_concepts"]),
        "streak_count": row["streak_count"],
        "last_completed_at": row["last_completed_at"],
        "current_task": row["current_task"],
    }


def create_profile(learner_id="demo_user", current_task=None):
    with _conn() as c:
        c.execute(
            """INSERT OR REPLACE INTO learner_profile
               (learner_id, avoidance_history, weak_concepts, streak_count,
                last_completed_at, current_task)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (learner_id, "[]", json.dumps(_default_weak_concepts()), 0, None, current_task),
        )
    return get_profile(learner_id)


def save_profile(profile):
    with _conn() as c:
        c.execute(
            """UPDATE learner_profile SET
                 avoidance_history = ?, weak_concepts = ?, streak_count = ?,
                 last_completed_at = ?, current_task = ?
               WHERE learner_id = ?""",
            (
                json.dumps(profile["avoidance_history"]),
                json.dumps(profile["weak_concepts"]),
                profile["streak_count"],
                profile["last_completed_at"],
                profile["current_task"],
                profile["learner_id"],
            ),
        )
    return profile


# --- profile mutation helpers -------------------------------------------------

def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def add_avoidance(profile, avoidance_type, raw_text):
    profile["avoidance_history"].append(
        {"timestamp": _now(), "type": avoidance_type, "raw_text": raw_text}
    )
    return profile


def lowest_confidence_concept(profile):
    wc = profile["weak_concepts"] or _default_weak_concepts()
    return min(wc, key=wc.get)


def adjust_concept(profile, concept, correct, step=0.2):
    wc = profile["weak_concepts"]
    cur = wc.get(concept, 0.5)
    cur = cur + step if correct else cur - step
    wc[concept] = max(0.0, min(1.0, round(cur, 2)))
    return profile


def bump_streak(profile):
    profile["streak_count"] += 1
    profile["last_completed_at"] = _now()
    return profile
