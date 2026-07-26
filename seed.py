"""Seed a 'returning user' so the demo opens on a profile that already knows them.

Run:  python seed.py
"""
import db

db.init_db()
p = db.create_profile("demo_user", current_task="stats homework")

# a prior session's worth of history
p["avoidance_history"] = [
    {"timestamp": "2026-07-25T19:12:00", "type": "overwhelm", "raw_text": "there's too much to do"},
    {"timestamp": "2026-07-25T20:05:00", "type": "task_aversion", "raw_text": "I just don't want to start"},
    {"timestamp": "2026-07-26T09:40:00", "type": "task_aversion", "raw_text": "keep putting it off"},
]
# fractions and factorising already flagged weak from last time
p["weak_concepts"].update({
    "fractions": 0.3,
    "factorising": 0.4,
    "linear_equations": 0.7,
})
p["streak_count"] = 3
p["last_completed_at"] = "2026-07-26T09:55:00"
db.save_profile(p)

print("Seeded demo_user:")
print(db.get_profile("demo_user"))
