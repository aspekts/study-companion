"""Seed a 'returning user' so the demo opens on a profile that already knows them.

Run:  python seed.py
"""
from collections import Counter

import db

LEARNER_ID = "demo_user"
CURRENT_TASK = "Complete the GCSE algebra practice set on linear equations and fractions"

db.init_db()
p = db.create_profile(LEARNER_ID, current_task=CURRENT_TASK)

# Fixed, chronological history makes every rehearsal start from the same story.
p["avoidance_history"] = [
    {
        "timestamp": "2026-07-22T18:10:00",
        "type": "low_confidence",
        "raw_text": "I understand the examples, but I do not think I can solve one alone.",
    },
    {
        "timestamp": "2026-07-23T17:45:00",
        "type": "overwhelm",
        "raw_text": "There are too many questions and I cannot see where to begin.",
    },
    {
        "timestamp": "2026-07-24T19:05:00",
        "type": "low_confidence",
        "raw_text": "Fractions usually go wrong for me, so I keep avoiding this page.",
    },
    {
        "timestamp": "2026-07-25T10:20:00",
        "type": "task_aversion",
        "raw_text": "I have opened the worksheet twice and still have not started.",
    },
    {
        "timestamp": "2026-07-25T16:40:00",
        "type": "low_confidence",
        "raw_text": "I am worried I will rearrange the equation the wrong way again.",
    },
    {
        "timestamp": "2026-07-26T09:30:00",
        "type": "low_confidence",
        "raw_text": "I managed some yesterday, but I still need help trusting my first step.",
    },
]

p["weak_concepts"].update(
    {
        "fractions": 0.25,
        "linear_equations": 0.45,
        "simultaneous_equations": 0.55,
        "indices": 0.60,
        "factorising": 0.72,
        "expanding_brackets": 0.80,
    }
)
p["streak_count"] = 4
p["last_completed_at"] = "2026-07-26T09:55:00"
db.save_profile(p)

profile = db.get_profile(LEARNER_ID)
dominant_type = Counter(
    entry["type"] for entry in profile["avoidance_history"]
).most_common(1)[0][0]
weakest_concept = min(profile["weak_concepts"], key=profile["weak_concepts"].get)

print(f"Seeded learner: {profile['learner_id']}")
print(f"Current task: {profile['current_task']}")
print(f"Streak: {profile['streak_count']}")
print(f"Dominant avoidance type: {dominant_type}")
print(f"Weakest concept: {weakest_concept}")
