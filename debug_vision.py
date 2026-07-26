"""Diagnose the multimodal 400. Tests vision with/without `format`, prints bodies."""
import time, base64, io, requests
from PIL import Image, ImageDraw

OLLAMA = "http://localhost:11434"
MODEL = "gemma4:e4b"

# real image with handwritten-style wrong working
img = Image.new("RGB", (600, 300), "white")
d = ImageDraw.Draw(img)
d.text((20, 40), "Solve 2x + 3 = 7", fill="black")
d.text((20, 110), "2x = 7 + 3", fill="black")
d.text((20, 160), "2x = 10", fill="black")
d.text((20, 210), "x = 5", fill="black")
buf = io.BytesIO(); img.save(buf, format="PNG")
b64 = base64.b64encode(buf.getvalue()).decode()
print(f"test image: {len(buf.getvalue())} bytes")

def call(label, payload):
    t = time.time()
    r = requests.post(f"{OLLAMA}/api/chat", json=payload, timeout=180)
    dt = time.time() - t
    print(f"\n[{label}] HTTP {r.status_code}  ({dt:.1f}s)")
    if r.status_code != 200:
        print("  body:", r.text[:400])
    else:
        print("  content:", r.json()["message"]["content"][:300])

base_msg = {"role": "user",
            "content": "Read this handwritten working. What is their final answer and is it correct?",
            "images": [b64]}

# A) vision, no format
call("A: vision, NO format", {"model": MODEL, "messages": [base_msg], "stream": False})

# B) vision, WITH format schema
schema = {"type": "object",
          "properties": {"extracted_answer": {"type": "string"},
                         "correct": {"type": "boolean"}},
          "required": ["extracted_answer", "correct"]}
call("B: vision, WITH format", {"model": MODEL, "messages": [base_msg],
                                "stream": False, "format": schema})
