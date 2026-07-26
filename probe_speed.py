"""Measure token throughput and the effect of think=false + num_predict."""
import time, requests
OLLAMA = "http://localhost:11434"; MODEL = "gemma4:e4b"

def probe(label, payload):
    payload = {"model": MODEL, "stream": False, **payload}
    t = time.time(); r = requests.post(f"{OLLAMA}/api/chat", json=payload, timeout=300)
    dt = time.time() - t
    if r.status_code != 200:
        print(f"[{label}] HTTP {r.status_code}: {r.text[:200]}"); return
    j = r.json()
    ec = j.get("eval_count", 0); ed = j.get("eval_duration", 1) / 1e9
    tps = ec / ed if ed else 0
    print(f"[{label}] {dt:.1f}s wall | {ec} tok gen | {tps:.1f} tok/s | reply: {j['message']['content'][:80]!r}")

msg = [{"role": "user", "content": "Classify avoidance in 'I keep putting off my homework'. "
        "Reply with JSON {type, reason}. type one of: overwhelm, task_aversion, distraction."}]

# 1. thinking default ON, uncapped
probe("think ON, uncapped", {"messages": msg})
# 2. thinking OFF, capped output
probe("think OFF, num_predict=120", {"messages": msg, "think": False, "options": {"num_predict": 120}})
# 3. thinking OFF, capped, low temp
probe("think OFF, np=80", {"messages": msg, "think": False, "options": {"num_predict": 80, "temperature": 0}})
