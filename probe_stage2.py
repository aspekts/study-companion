"""Stage-2 probe: can a TEXT-only call find the first wrong line in a transcription?

Vision reliably transcribes but reports 'none' even when a line is wrong (probe 1).
Text calls are ~4x faster than vision, so pushing the reasoning into a second text
call should be both faster and more accurate. Also times a downscaled image.
"""
import io
import time
import base64

import requests
from PIL import Image, ImageDraw, ImageFont

OLLAMA = "http://localhost:11434"
MODEL = "gemma4:e4b"
QUESTION = "Solve  5x - 4 = 2x + 11."

WRONG_T = "5x - 4 = 2x + 11 ; 5x - 2x = 11 - 4 ; 3x = 7 ; x = 7/3"
RIGHT_T = "5x - 4 = 2x + 11 ; 5x - 2x = 11 + 4 ; 3x = 15 ; x = 5"

ERROR_SCHEMA = {
    "type": "object",
    "properties": {
        "first_error_line": {"type": "string"},
        "explanation": {"type": "string"},
    },
    "required": ["first_error_line", "explanation"],
}


def error_prompt(transcription):
    return (
        f"A student was asked: {QUESTION}\n"
        f"Their working, line by line, was:\n{transcription}\n\n"
        "Check each line against the line before it. Find the FIRST line that does "
        "not follow correctly from the previous line.\n"
        "Return JSON with keys:\n"
        "  first_error_line: that line copied exactly, or 'none' if all lines are correct\n"
        "  explanation: one short sentence naming the mistake, aimed at the student"
    )


def call(prompt, schema, image=None, num_predict=180):
    msg = {"role": "user", "content": prompt}
    if image is not None:
        msg["images"] = [base64.b64encode(image).decode("ascii")]
    payload = {
        "model": MODEL, "messages": [msg], "format": schema, "stream": False,
        "think": False, "options": {"temperature": 0.0, "num_predict": num_predict},
    }
    t = time.time()
    r = requests.post(f"{OLLAMA}/api/chat", json=payload, timeout=300)
    dt = time.time() - t
    r.raise_for_status()
    return r.json()["message"]["content"], dt


print("=== stage 2: text-only error finding (3 runs each, checking stability) ===")
for label, t in [("WRONG (expect '5x - 2x = 11 - 4')", WRONG_T), ("RIGHT (expect 'none')", RIGHT_T)]:
    print(f"\n{label}")
    for i in range(3):
        c, dt = call(error_prompt(t), ERROR_SCHEMA)
        print(f"  run{i + 1} {dt:5.1f}s  {c.strip()[:260]}")

# --- image size vs latency ------------------------------------------------
FONT = None
for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
          "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]:
    try:
        FONT = ImageFont.truetype(p, 40)
        break
    except OSError:
        continue


def make_image(lines, scale=1.0):
    img = Image.new("RGB", (760, 90 + 70 * len(lines)), "white")
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        d.text((40, 40 + 70 * i), line, fill=(20, 20, 60), font=FONT)
    if scale != 1.0:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


LINES = ["5x - 4 = 2x + 11", "5x - 2x = 11 - 4", "3x = 7", "x = 7/3"]
TRANSCRIBE_SCHEMA = {
    "type": "object",
    "properties": {"transcription": {"type": "string"}, "extracted_answer": {"type": "string"}},
    "required": ["transcription", "extracted_answer"],
}
TRANSCRIBE_PROMPT = (
    "This image is a photo of a student's handwritten working. Act as a transcriber, "
    "not a solver.\n"
    f"The question they were given was: {QUESTION}\n"
    "Do NOT solve the question yourself. Do NOT write what the answer should be. "
    "Report ONLY what is physically written, even if it is wrong.\n"
    "Return JSON with keys:\n"
    "  transcription: every written line, in order, joined by ' ; '\n"
    "  extracted_answer: the LAST line of their working, copied exactly as written"
)

print("\n=== vision transcription: image scale vs latency/accuracy ===")
for scale in (1.0, 0.6):
    img = make_image(LINES, scale)
    c, dt = call(TRANSCRIBE_PROMPT, TRANSCRIBE_SCHEMA, image=img, num_predict=160)
    print(f"\n  scale {scale} ({len(img) // 1024} KB)  {dt:.1f}s\n    {c.strip()[:300]}")
