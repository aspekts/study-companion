"""Decisive: does think=false break `format` on 0.32.4? And is fast vision viable?"""
import time, base64, io, requests, json
from PIL import Image, ImageDraw
OLLAMA = "http://localhost:11434"; MODEL = "gemma4:e4b"

schema = {"type": "object",
          "properties": {"type": {"type": "string"}, "reason": {"type": "string"}},
          "required": ["type", "reason"]}

def probe(label, payload):
    payload = {"model": MODEL, "stream": False, **payload}
    t = time.time(); r = requests.post(f"{OLLAMA}/api/chat", json=payload, timeout=300)
    dt = time.time() - t
    if r.status_code != 200:
        print(f"[{label}] HTTP {r.status_code}: {r.text[:200]}"); return
    c = r.json()["message"]["content"]
    clean = c.strip().startswith("{")  # format honored => no ``` fence / prose
    try: json.loads(c); parses = True
    except Exception: parses = False
    print(f"[{label}] {dt:.1f}s | clean_json={clean} parses={parses} | {c[:90]!r}")

msg = [{"role": "user", "content": "Classify avoidance in 'I keep putting off homework'. "
        "JSON keys: type, reason. type one of overwhelm, task_aversion, distraction."}]

# THE decisive test: think OFF + format -> is format honored (clean JSON) and fast?
probe("think OFF + FORMAT", {"messages": msg, "think": False,
                             "format": schema, "options": {"num_predict": 120}})

# vision, fast config
img = Image.new("RGB", (600, 300), "white"); d = ImageDraw.Draw(img)
for i, line in enumerate(["Solve 2x + 3 = 7", "2x = 7 + 3", "2x = 10", "x = 5"]):
    d.text((20, 40 + i*55), line, fill="black")
buf = io.BytesIO(); img.save(buf, format="PNG")
b64 = base64.b64encode(buf.getvalue()).decode()
vmsg = [{"role": "user", "images": [b64],
         "content": "Read this handwritten working. JSON keys: extracted_answer, correct(bool). "
                    "The correct answer is x=2."}]
probe("VISION think OFF np=150", {"messages": vmsg, "think": False, "options": {"num_predict": 150}})
