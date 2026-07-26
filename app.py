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
from flask import Flask, request, jsonify, render_template

import db
import gemma
import schemas

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
db.init_db()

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
    p = db.get_profile(LEARNER)
    concept = db.lowest_confidence_concept(p)
    result = gemma.chat_json(
        messages=[{
            "role": "user",
            "content": (
                f"Generate one {SUBJECT} question targeting the learner's weakest "
                f"concept: {concept}. Keep it answerable by hand on paper in under 3 "
                "minutes. Return JSON with keys: question, concept_tested, correct_answer. "
                f"concept_tested must be exactly '{concept}'."
            ),
        }],
        schema=schemas.DIAGNOSTIC,
    )
    return jsonify(result)


@app.post("/answer-photo")
def answer_photo():
    # multipart: image file + form fields question, correct_answer, concept_tested
    img = request.files["image"].read()
    question = request.form["question"]
    correct_answer = request.form["correct_answer"]
    concept = request.form["concept_tested"]

    result = gemma.chat_json(
        messages=[gemma.image_message(
            (
                f"This image shows a learner's handwritten working for the question: "
                f"{question}. Correct answer: {correct_answer}. Read the working, extract "
                "their final answer, identify the specific line where an error first occurs "
                f"(if any, else 'none'), and state whether {concept} is understood. Return "
                "JSON with keys: extracted_answer, correct, error_line, concept_understood."
            ),
            img,
        )],
        schema=schemas.GRADE_PHOTO,
    )

    p = db.get_profile(LEARNER)
    db.adjust_concept(p, concept, bool(result["concept_understood"]))
    db.save_profile(p)
    return jsonify({**result, "weak_concepts": p["weak_concepts"]})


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
