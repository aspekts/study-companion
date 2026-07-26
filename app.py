"""Study Companion backend -- Flask + Gemma 4 via Ollama.

Run:  python app.py   (binds 127.0.0.1:8090 for Nginx Proxy Manager)
Endpoints:
  GET  /            -> minimal single-page UI
  GET  /health      -> Ollama + model check
  GET  /profile     -> current learner profile (for the reflection screen)
  POST /checkin     -> classify avoidance type from free text
  GET  /next-step   -> micro-step + nudge, conditioned on profile
  POST /diagnostic  -> one question targeting weakest concept
  POST /answer-photo-> multimodal grade of a handwritten answer photo
  POST /complete    -> mark micro-step done, bump streak
"""
import os
import threading

from flask import Flask, request, jsonify, render_template

import db
import gemma
import grading
import questions
import schemas

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
db.init_db()

# Preload the model in the background so the first demo click isn't the one that
# pays Ollama's ~23s cold load. Daemon thread: never blocks startup or shutdown.
threading.Thread(target=gemma.warm, daemon=True).start()

LEARNER = "demo_user"
SUBJECT = "GCSE-level algebra"


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    ok, detail = gemma.health()
    return jsonify({"ok": ok, **detail}), (200 if ok else 503)


@app.get("/profile")
def profile():
    return jsonify(db.get_profile(LEARNER))


@app.post("/checkin")
def checkin():
    data = request.get_json(force=True)
    raw_text = data["raw_text"]
    p = db.get_profile(LEARNER)
    if data.get("current_task"):
        p["current_task"] = data["current_task"]

    result = gemma.chat_json(
        messages=[{
            "role": "user",
            "content": (
                f"A learner said: '{raw_text}'. They are meant to be working on: "
                f"{p['current_task']}. Classify their avoidance type as one of: "
                f"{', '.join(schemas.AVOIDANCE_TYPES)}. "
                "Return JSON with keys: type, confidence, one_sentence_reason."
            ),
        }],
        schema=schemas.CLASSIFY_AVOIDANCE,
    )
    db.add_avoidance(p, result["type"], raw_text)
    db.save_profile(p)
    return jsonify(result)


@app.get("/next-step")
def next_step():
    p = db.get_profile(LEARNER)
    last_type = p["avoidance_history"][-1]["type"] if p["avoidance_history"] else "task_aversion"
    weak = sorted(p["weak_concepts"].items(), key=lambda kv: kv[1])[:3]
    weak_str = ", ".join(f"{k} ({v})" for k, v in weak)

    result = gemma.chat_json(
        messages=[{
            "role": "user",
            "content": (
                f"Learner's avoidance type is {last_type}. Their recent weak concepts "
                f"are {weak_str}. Their task is {p['current_task']}. Generate ONE tiny "
                "first step (under 2 minutes of effort) sized specifically to overcome "
                f"{last_type}, and one short, non-generic sentence of encouragement that "
                "references their actual pattern if relevant. Return JSON with keys: "
                "micro_step, nudge_text."
            ),
        }],
        schema=schemas.MICRO_STEP,
    )
    return jsonify(result)


@app.post("/diagnostic")
def diagnostic():
    # Served from a hand-verified bank, NOT model-generated: gemma4:e4b invents
    # plausible questions but gets its own 'correct answer' wrong, which would
    # break photo grading (grading compares against this answer). See questions.py.
    p = db.get_profile(LEARNER)
    concept = db.lowest_confidence_concept(p)
    return jsonify(questions.get_question(concept))


@app.post("/answer-photo")
def answer_photo():
    """Grade photographed working in two stages: Gemma reads, we judge.

    Stage 1 (always): Gemma transcribes the image and copies out the final line.
    It is never told the correct answer here -- when it was, it echoed that
    answer back instead of reading the page.
    Stage 2 (only when the answer is wrong): Gemma locates the offending line.
    Gating this matters -- asked to audit correct working it invented a mistake
    3 runs out of 3. See grading.py.
    """
    # multipart: image file + form fields question, correct_answer, concept_tested
    img = request.files["image"].read()
    question = request.form["question"]
    correct_answer = request.form["correct_answer"]
    concept = request.form["concept_tested"]

    read = gemma.chat_json(
        messages=[gemma.image_message(
            (
                "This image is a photo of a student's handwritten working. Act as a "
                "transcriber, not a solver.\n"
                f"The question they were given was: {question}\n"
                "Do NOT solve the question yourself. Do NOT write what the answer "
                "should be. Report ONLY what is physically written, even if it is "
                "wrong.\n"
                "Return JSON with keys:\n"
                "  transcription: every written line, in order, joined by ' ; '\n"
                "  extracted_answer: the LAST line of their working, copied exactly "
                "as written"
            ),
            img,
        )],
        schema=schemas.TRANSCRIBE_PHOTO,
    )
    transcription = read["transcription"]
    extracted = read["extracted_answer"] or grading.last_line(transcription)
    correct = grading.answers_match(extracted, correct_answer)

    if correct:
        error_line, explanation = "none", "Every line follows. That is the method, not luck."
    else:
        found = gemma.chat_json(
            messages=[{
                "role": "user",
                "content": (
                    f"A student was asked: {question}\n"
                    f"The correct answer is {correct_answer}. The student answered "
                    f"{extracted}, which is wrong, so exactly one of their lines "
                    "contains the mistake.\n"
                    f"Their working, line by line, was:\n{transcription}\n\n"
                    "Working downwards, find the FIRST line that does not follow "
                    "correctly from the line directly above it. That is the line where "
                    "the mistake was made -- later lines may be consistent with it and "
                    "are not the error.\n"
                    "Return JSON with keys:\n"
                    "  first_error_line: that line copied exactly from the working above\n"
                    "  explanation: one short sentence, addressed to the student as "
                    "'you', naming what they did wrong on that line. No LaTeX, no "
                    "dollar signs."
                ),
            }],
            schema=schemas.FIND_ERROR,
            num_predict=130,
        )
        error_line, explanation = found["first_error_line"], found["explanation"]

    p = db.get_profile(LEARNER)
    db.adjust_concept(p, concept, correct)
    db.save_profile(p)
    return jsonify({
        "extracted_answer": extracted,
        "correct": correct,
        "error_line": error_line,
        "explanation": explanation,
        "concept_understood": correct,
        "transcription": transcription,
        "weak_concepts": p["weak_concepts"],
    })


@app.post("/complete")
def complete():
    p = db.get_profile(LEARNER)
    db.bump_streak(p)
    db.save_profile(p)
    return jsonify({"streak_count": p["streak_count"], "last_completed_at": p["last_completed_at"]})


if __name__ == "__main__":
    # 127.0.0.1 only: Nginx Proxy Manager (host-networked) reaches it directly,
    # so no ufw / Oracle security-list rule is needed. 9090 is Cockpit -> use 8090.
    port = int(os.environ.get("PORT", "8090"))
    host = os.environ.get("HOST", "127.0.0.1")
    debug = os.environ.get("FLASK_DEBUG", "").lower() in {"1", "true", "yes"}
    app.run(host=host, port=port, debug=debug)
