"""Compare answer-primed vs extract-only vision prompts on known images.

Hypothesis being tested: telling the model the correct answer in the prompt makes
it parrot that answer back as `extracted_answer` instead of reading the photo.
Run:  ./.venv/bin/python probe_vision_prompt.py
"""
import io
import time
import base64

import requests
from PIL import Image, ImageDraw, ImageFont

OLLAMA = "http://localhost:11434"
MODEL = "gemma4:e4b"

QUESTION = "Solve  5x - 4 = 2x + 11."
CORRECT = "x = 5"

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def _font(size):
    for p in FONT_PATHS:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_image(lines):
    img = Image.new("RGB", (760, 90 + 70 * len(lines)), "white")
    d = ImageDraw.Draw(img)
    f = _font(40)
    for i, line in enumerate(lines):
        d.text((40, 40 + 70 * i), line, fill=(20, 20, 60), font=f)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# Working that reaches the WRONG answer: subtracts 4 instead of adding it.
WRONG = make_image(["5x - 4 = 2x + 11", "5x - 2x = 11 - 4", "3x = 7", "x = 7/3"])
# Working that reaches the RIGHT answer.
RIGHT = make_image(["5x - 4 = 2x + 11", "5x - 2x = 11 + 4", "3x = 15", "x = 5"])

PRIMED_PROMPT = (
    f"This image shows a learner's handwritten working for the question: {QUESTION}. "
    f"Correct answer: {CORRECT}. Read the working, extract their final answer, identify "
    "the specific line where an error first occurs (if any, else 'none'), and state "
    "whether linear_equations is understood. Return JSON with keys: extracted_answer, "
    "correct, error_line, concept_understood."
)

EXTRACT_PROMPT = (
    "This image is a photo of a student's handwritten working. Act as a transcriber, "
    "not a solver.\n"
    f"The question they were given was: {QUESTION}\n"
    "Do NOT solve the question yourself. Do NOT write what the answer should be. "
    "Report ONLY what is physically written in the image, even if it is wrong.\n"
    "Return JSON with keys:\n"
    "  transcription: every written line, in order, joined by ' ; '\n"
    "  extracted_answer: the LAST line of their working, copied exactly as written\n"
    "  first_error_line: copy the first written line that contains a mathematical "
    "mistake, or 'none' if every line follows correctly from the one above it"
)

PRIMED_SCHEMA = {
    "type": "object",
    "properties": {
        "extracted_answer": {"type": "string"},
        "correct": {"type": "boolean"},
        "error_line": {"type": "string"},
        "concept_understood": {"type": "boolean"},
    },
    "required": ["extracted_answer", "correct", "error_line", "concept_understood"],
}

EXTRACT_SCHEMA = {
    "type": "object",
    "properties": {
        "transcription": {"type": "string"},
        "extracted_answer": {"type": "string"},
        "first_error_line": {"type": "string"},
    },
    "required": ["transcription", "extracted_answer", "first_error_line"],
}


def call(prompt, schema, image, num_predict=220):
    payload = {
        "model": MODEL,
        "messages": [{
            "role": "user",
            "content": prompt,
            "images": [base64.b64encode(image).decode("ascii")],
        }],
        "format": schema,
        "stream": False,
        "think": False,
        "options": {"temperature": 0.0, "num_predict": num_predict},
    }
    t = time.time()
    r = requests.post(f"{OLLAMA}/api/chat", json=payload, timeout=300)
    dt = time.time() - t
    r.raise_for_status()
    return r.json()["message"]["content"], dt


for img_label, img, truth in [("WRONG working (wrote x = 7/3)", WRONG, "x = 7/3"),
                              ("RIGHT working (wrote x = 5)", RIGHT, "x = 5")]:
    print(f"\n{'=' * 70}\nIMAGE: {img_label}   ground truth final line = {truth}\n{'=' * 70}")
    for name, prompt, schema in [("A/primed (current)", PRIMED_PROMPT, PRIMED_SCHEMA),
                                 ("B/extract-only", EXTRACT_PROMPT, EXTRACT_SCHEMA)]:
        try:
            content, dt = call(prompt, schema, img)
            print(f"\n  [{name}]  {dt:.1f}s\n    {content[:500]}")
        except Exception as e:  # noqa: BLE001
            print(f"\n  [{name}]  FAILED: {e}")
