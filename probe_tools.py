"""Does gemma4:e4b do NATIVE tool-calling on this Ollama, with think=false, fast?

Checks the three things the feature depends on:
  1. it emits a real tool_calls array (not prose describing a call)
  2. it picks the RIGHT tool for the intent, and fills enum args from our bank
  3. it does so in demo-viable wall-clock on this CPU box
"""
import json
import time

import requests

OLLAMA = "http://localhost:11434"
MODEL = "gemma4:e4b"

CONCEPTS = ["surds", "indices", "fractions", "linear_equations",
            "quadratic_equations", "straight_line", "percentages", "volume"]

TOOLS = [
    {"type": "function", "function": {
        "name": "serve_practice_question",
        "description": "Give the learner a practice question from the verified question "
                       "bank. Use when they are ready to attempt maths, or ask for a "
                       "question, or say they want to start.",
        "parameters": {"type": "object", "properties": {
            "concept": {"type": "string", "enum": CONCEPTS,
                        "description": "Which concept to test."}},
            "required": ["concept"]}}},
    {"type": "function", "function": {
        "name": "give_micro_step",
        "description": "Give one tiny first action, under two minutes. Use when the "
                       "learner is stuck, overwhelmed, avoiding, or cannot begin.",
        "parameters": {"type": "object", "properties": {
            "reason": {"type": "string", "description": "Why they need a smaller step."}},
            "required": ["reason"]}}},
    {"type": "function", "function": {
        "name": "show_progress",
        "description": "Show the learner their streak and what they have improved on. "
                       "Use when they ask how they are doing or want reassurance.",
        "parameters": {"type": "object", "properties": {}}}},
]

CASES = [
    ("ready to work",     "ok I think I can try a surds question now"),
    ("overwhelmed",       "there are 30 questions and I can't even start"),
    ("wants reassurance", "am I actually getting any better at this?"),
    ("names a topic",     "can you test me on fractions"),
]

SYSTEM = ("You are a National 5 Maths study coach. Decide what to do next for the "
          "learner by calling exactly one tool. Never answer the maths yourself.")

print(f"model={MODEL}\n")
ok = 0
for label, text in CASES:
    payload = {
        "model": MODEL,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": text}],
        "tools": TOOLS,
        "stream": False,
        "think": False,
        "keep_alive": "8h",
        "options": {"temperature": 0.0, "num_predict": 200},
    }
    t = time.time()
    try:
        r = requests.post(f"{OLLAMA}/api/chat", json=payload, timeout=300)
    except Exception as e:  # noqa: BLE001
        print(f"[{label:18}] REQUEST FAILED {e}")
        continue
    dt = time.time() - t
    if r.status_code != 200:
        print(f"[{label:18}] HTTP {r.status_code}: {r.text[:160]}")
        continue
    msg = r.json().get("message", {})
    calls = msg.get("tool_calls") or []
    if calls:
        fn = calls[0].get("function", {})
        args = fn.get("args") if "args" in fn else fn.get("arguments")
        print(f"[{label:18}] {dt:5.1f}s  NATIVE tool_call -> {fn.get('name')}({json.dumps(args)})")
        ok += 1
    else:
        print(f"[{label:18}] {dt:5.1f}s  NO tool_calls; content={msg.get('content','')[:110]!r}")

print(f"\n{ok}/{len(CASES)} produced a native tool call")
