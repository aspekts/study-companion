"""Stage-2b: error-finding GATED on a known-wrong answer, and grounded with the truth.

Probe 2 showed an ungated 'find the error' text call invents errors in correct
working (3/3 false positives) and lands one line late on wrong working. Here we
only ask when Python has already proven the answer wrong, and we tell the model
both the student's answer and the real one.
"""
import time
import requests

OLLAMA = "http://localhost:11434"
MODEL = "gemma4:e4b"
QUESTION = "Solve  5x - 4 = 2x + 11."
CORRECT = "x = 5"
WRONG_T = "5x - 4 = 2x + 11 ; 5x - 2x = 11 - 4 ; 3x = 7 ; x = 7/3"

SCHEMA = {
    "type": "object",
    "properties": {
        "first_error_line": {"type": "string"},
        "explanation": {"type": "string"},
    },
    "required": ["first_error_line", "explanation"],
}


def prompt(transcription, student_answer):
    return (
        f"A student was asked: {QUESTION}\n"
        f"The correct answer is {CORRECT}. The student answered {student_answer}, "
        "which is wrong, so exactly one of their lines contains the mistake.\n"
        f"Their working, line by line, was:\n{transcription}\n\n"
        "Working downwards, find the FIRST line that does not follow correctly from "
        "the line directly above it. That is the line where the mistake was made -- "
        "later lines may be consistent with it and are not the error.\n"
        "Return JSON with keys:\n"
        "  first_error_line: that line copied exactly from the working above\n"
        "  explanation: one short sentence, addressed to the student as 'you', naming "
        "what they did wrong on that line. No LaTeX, no dollar signs."
    )


for i in range(4):
    t = time.time()
    r = requests.post(f"{OLLAMA}/api/chat", json={
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt(WRONG_T, "x = 7/3")}],
        "format": SCHEMA, "stream": False, "think": False,
        "options": {"temperature": 0.0, "num_predict": 130},
    }, timeout=300)
    dt = time.time() - t
    print(f"run{i + 1} {dt:5.1f}s  {r.json()['message']['content'].strip()[:300]}\n")
print("expected first_error_line: '5x - 2x = 11 - 4'  (should NOT be '3x = 7')")
