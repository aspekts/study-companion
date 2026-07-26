"""SQLite persistence for the single demo learner profile.

One row keyed by learner_id (default 'demo_user'). JSON blobs for the list/dict
fields keep it dead simple -- no migrations, no ORM, fine for a hackathon.
"""
import os
import json
import sqlite3
import datetime
from pathlib import Path

import questions

# STUDY_DB lets a test run point at a throwaway copy instead of the live demo
# profile, which a rehearsal would otherwise overwrite.
DB_PATH = Path(os.environ.get("STUDY_DB") or Path(__file__).parent / "profiles.db")

# Columns added after the first release. Existing profiles.db files are migrated
# in place rather than recreated -- the live database holds the demo learner's
# real history, and dropping it to add a column would erase the personalisation
# the whole app is about.
_ADDED_COLUMNS = {
    "topic_area": "TEXT",
    "seen_questions": "TEXT NOT NULL DEFAULT '[]'",
}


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
        existing = {row["name"] for row in c.execute("PRAGMA table_info(learner_profile)")}
        for column, definition in _ADDED_COLUMNS.items():
            if column not in existing:
                c.execute(f"ALTER TABLE learner_profile ADD COLUMN {column} {definition}")


def _default_weak_concepts(topic_area=None):
    """Starting confidence for the concepts this learner is actually studying.

    With a topic routed, only that area's concepts are tracked -- a learner
    doing statistics should not be carrying a confidence score for surds, and
    the diagnostic picks the weakest concept from this dict. With no topic yet,
    the whole bank is tracked so the app still works before routing.
    """
    concepts = (questions.concepts_for_area(topic_area) if topic_area
                else questions.all_concepts())
    return {concept: 0.5 for concept in concepts}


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
        "topic_area": row["topic_area"],
        "seen_questions": json.loads(row["seen_questions"] or "[]"),
    }


def create_profile(learner_id="demo_user", current_task=None):
    with _conn() as c:
        c.execute(
            """INSERT OR REPLACE INTO learner_profile
               (learner_id, avoidance_history, weak_concepts, streak_count,
                last_completed_at, current_task, topic_area, seen_questions)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (learner_id, "[]", json.dumps(_default_weak_concepts()), 0, None,
             current_task, None, "[]"),
        )
    return get_profile(learner_id)


def save_profile(profile):
    with _conn() as c:
        c.execute(
            """UPDATE learner_profile SET
                 avoidance_history = ?, weak_concepts = ?, streak_count = ?,
                 last_completed_at = ?, current_task = ?, topic_area = ?,
                 seen_questions = ?
               WHERE learner_id = ?""",
            (
                json.dumps(profile["avoidance_history"]),
                json.dumps(profile["weak_concepts"]),
                profile["streak_count"],
                profile["last_completed_at"],
                profile["current_task"],
                profile.get("topic_area"),
                json.dumps(profile.get("seen_questions", [])),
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


def set_topic(profile, topic_area, focus_concept=None):
    """Point the profile at one SQA area, keeping any evidence already gathered.

    Confidence scores for concepts the learner has already been tested on are
    carried over rather than reset -- routing to a new topic is not a reason to
    forget that they struggled with fractions. `focus_concept` is placed first
    so that while everything is still level at 0.5, the weakest-concept pick
    lands on what the learner actually said they were working on; once real
    evidence exists, the scores decide and the ordering stops mattering.
    """
    previous = profile.get("weak_concepts") or {}
    concepts = questions.concepts_for_area(topic_area)
    if focus_concept in concepts:
        concepts = [focus_concept] + [c for c in concepts if c != focus_concept]

    profile["topic_area"] = topic_area
    profile["weak_concepts"] = {c: previous.get(c, 0.5) for c in concepts}
    return profile


def mark_seen(profile, question_id):
    """Record a question as served so the next diagnostic asks a different one."""
    seen = profile.setdefault("seen_questions", [])
    if question_id and question_id not in seen:
        seen.append(question_id)
    return profile


def lowest_confidence_concept(profile):
    wc = profile["weak_concepts"] or _default_weak_concepts(profile.get("topic_area"))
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
