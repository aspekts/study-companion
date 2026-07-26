"""Study Companion backend -- Flask + Gemma 4 via Ollama.

Run:  python app.py   (binds 127.0.0.1:8090 for Nginx Proxy Manager)
Endpoints:
  GET  /            -> minimal single-page UI
  GET  /health      -> Ollama + model check
  GET  /profile     -> current learner profile (for the reflection screen)
  POST /checkin     -> classify avoidance type from free text
  POST /topic       -> route free-text topic to an SQA area, seed its concepts
  GET  /next-step   -> micro-step + nudge, conditioned on profile
  POST /diagnostic  -> one question targeting weakest concept
  POST /answer-photo-> multimodal grade of a handwritten answer photo
  POST /complete    -> mark micro-step done, bump streak
"""
import os
import threading
from pathlib import Path

from flask import Flask, request, jsonify, render_template
from werkzeug.exceptions import RequestEntityTooLarge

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
SUBJECT = "National 5 Maths"

ALLOWED_IMAGES = {
    ".jpg": ("image/jpeg", "jpeg"),
    ".jpeg": ("image/jpeg", "jpeg"),
    ".png": ("image/png", "png"),
    ".webp": ("image/webp", "webp"),
}


def _json_error(message, status):
    return jsonify({"error": message}), status


def _valid_image_signature(image_bytes, image_format):
    if image_format == "jpeg":
        return image_bytes.startswith(b"\xff\xd8\xff")
    if image_format == "png":
        return image_bytes.startswith(b"\x89PNG\r\n\x1a\n")
    if image_format == "webp":
        return (
            len(image_bytes) >= 12
            and image_bytes.startswith(b"RIFF")
            and image_bytes[8:12] == b"WEBP"
        )
    return False


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/health")
def health():
    ok, detail = gemma.health()
    if not ok:
        return _json_error("The configured model is not ready. Try again shortly.", 503)
    return jsonify({"ok": True, **detail})


@app.get("/profile")
def profile():
    return jsonify(db.get_profile(LEARNER))


@app.post("/checkin")
def checkin():
    if not request.is_json:
        return _json_error("Send the check-in as JSON and try again.", 400)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _json_error("Send a valid JSON check-in and try again.", 400)

    raw_text = data.get("raw_text")
    if not isinstance(raw_text, str):
        return _json_error("Enter a short check-in and try again.", 400)
    raw_text = raw_text.strip()
    if not raw_text:
        return _json_error("Enter a short check-in and try again.", 400)
    if len(raw_text) > 1000:
        return _json_error("Keep the check-in to 1000 characters or fewer.", 400)

    current_task = data.get("current_task")
    if current_task is not None and not isinstance(current_task, str):
        return _json_error("Enter the current task as text and try again.", 400)

    p = db.get_profile(LEARNER)
    if isinstance(current_task, str) and current_task.strip():
        p["current_task"] = current_task.strip()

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


def _area_menu():
    """The routing options, written out for the model: area, blurb, concepts."""
    lines = []
    for area, meta in questions.TOPIC_AREAS.items():
        covered = ", ".join(
            questions.display_name(c).lower() for c in questions.concepts_for_area(area)
        )
        lines.append(f"- {area}: {meta['display']} -- {meta['blurb']}. Concepts: {covered}.")
    return "\n".join(lines)


def _topic_summary(profile):
    """What the learner's routed topic will actually cover, for the UI."""
    area = profile.get("topic_area")
    meta = questions.TOPIC_AREAS.get(area)
    return {
        "topic_area": area,
        "topic_area_display": meta["display"] if meta else None,
        "topic_area_blurb": meta["blurb"] if meta else None,
        "concepts": [
            {"concept": c, "display": questions.display_name(c)}
            for c in profile["weak_concepts"]
        ],
    }


@app.post("/topic")
def topic():
    """Route free text ('stats homework') to one verified SQA area.

    This is the only place the model gets to make a decision about the maths,
    and it is a classification into a fixed enum -- the thing it is reliably
    good at. It cannot name a topic the bank has no questions for, and it is
    never asked for an answer. Everything the learner is served afterwards is
    drawn from questions.py for the area chosen here.
    """
    if not request.is_json:
        return _json_error("Send the topic as JSON and try again.", 400)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return _json_error("Send a valid JSON topic and try again.", 400)

    raw_text = data.get("raw_text") or data.get("current_task")
    if not isinstance(raw_text, str) or not raw_text.strip():
        return _json_error("Tell me what you are working on and try again.", 400)
    raw_text = raw_text.strip()
    if len(raw_text) > 1000:
        return _json_error("Keep the topic to 1000 characters or fewer.", 400)

    result = gemma.chat_json(
        messages=[{
            "role": "user",
            "content": (
                f"A National 5 Maths learner said they are working on: '{raw_text}'.\n"
                f"Route them to ONE topic area:\n{_area_menu()}\n\n"
                "Choose the area that best covers what they described, and the single "
                "concept within it that their words point at most directly. If they are "
                "vague, choose the area their wording is closest to. Return JSON with "
                "keys: topic_area, focus_concept, one_sentence_reason."
            ),
        }],
        schema=schemas.TOPIC_ROUTE,
    )

    # Constrained decoding already limits these to the bank's keys; re-check
    # anyway, because a topic we cannot serve questions for would break the
    # diagnostic rather than the routing, several screens later.
    area = result.get("topic_area")
    if area not in questions.TOPIC_AREAS:
        area = questions.DEFAULT_AREA
    focus = result.get("focus_concept")
    if questions.area_of(focus) != area:
        focus = None

    p = db.get_profile(LEARNER)
    p["current_task"] = raw_text
    db.set_topic(p, area, focus)
    db.save_profile(p)

    return jsonify({
        **_topic_summary(p),
        "focus_concept": focus,
        "one_sentence_reason": result.get("one_sentence_reason", ""),
        "current_task": p["current_task"],
        "weak_concepts": p["weak_concepts"],
    })


@app.get("/next-step")
def next_step():
    p = db.get_profile(LEARNER)
    last_type = p["avoidance_history"][-1]["type"] if p["avoidance_history"] else "task_aversion"
    weak = sorted(p["weak_concepts"].items(), key=lambda kv: kv[1])[:3]
    weak_str = ", ".join(f"{questions.display_name(k)} ({v})" for k, v in weak)

    area = questions.TOPIC_AREAS.get(p.get("topic_area"))
    topic_str = (f"They are working through {area['display']} ({area['blurb']}). "
                 if area else "")

    result = gemma.chat_json(
        messages=[{
            "role": "user",
            "content": (
                f"Learner's avoidance type is {last_type}. {topic_str}"
                f"Their recent weak concepts are {weak_str}. Their task is "
                f"{p['current_task']}. Generate ONE tiny first step (under 2 minutes "
                f"of effort) sized specifically to overcome {last_type} and pointed at "
                "the topic above, and one short, non-generic sentence of encouragement "
                "that references their actual pattern if relevant. Write any maths in "
                "plain text -- no LaTeX, no dollar signs. Return JSON with keys: "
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
    try:
        # `seen` is the learner's own history, so coming back a second time asks
        # a different question about the same weak concept rather than the one
        # they have just worked through.
        result = questions.get_question(concept, seen=p.get("seen_questions", ()))
    except Exception:  # noqa: BLE001
        app.logger.exception("Diagnostic question lookup failed")
        return _json_error("Could not choose a diagnostic question. Try again.", 500)
    required = ("question", "concept_tested", "correct_answer")
    if (
        not isinstance(result, dict)
        or any(not isinstance(result.get(key), str) or not result[key].strip() for key in required)
    ):
        app.logger.error("Diagnostic question lookup returned an incomplete result")
        return _json_error("Could not choose a diagnostic question. Try again.", 500)
    db.mark_seen(p, result.get("question_id"))
    db.save_profile(p)
    return jsonify(result)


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
    if request.mimetype != "multipart/form-data":
        return _json_error("Upload the answer as an image and try again.", 400)

    required_fields = ("question", "correct_answer", "concept_tested")
    fields = {name: request.form.get(name) for name in required_fields}
    if any(not isinstance(value, str) or not value.strip() for value in fields.values()):
        return _json_error("The photo submission is incomplete. Try again.", 400)

    upload = request.files.get("image")
    if upload is None:
        return _json_error("Choose an image of the working and try again.", 400)
    if not upload.filename:
        return _json_error("Choose an image with a filename and try again.", 400)

    extension = Path(upload.filename).suffix.lower()
    allowed = ALLOWED_IMAGES.get(extension)
    if allowed is None:
        return _json_error("Use a JPEG, PNG, or WebP image and try again.", 400)
    expected_mime, image_format = allowed
    if not upload.mimetype.startswith("image/") or upload.mimetype != expected_mime:
        return _json_error("The selected file is not a supported image. Try another file.", 400)

    img = upload.read()
    if not img:
        return _json_error("The selected image is empty. Try another file.", 400)
    if not _valid_image_signature(img, image_format):
        return _json_error("The selected file is not a valid image. Try another file.", 400)

    question = fields["question"].strip()
    correct_answer = fields["correct_answer"].strip()
    concept = fields["concept_tested"].strip()
    if concept not in schemas.CONCEPTS:
        return _json_error("The photo submission has an invalid concept. Choose a new question.", 400)

    # The question is deliberately NOT in this prompt. When it was, a photo of a
    # BLANK page came back with fully invented working ("5x - 4 = 2x + 11 ; 3x =
    # 15", legible: true) -- the model pattern-completed the question it had been
    # shown. Without it, a blank page returns "" and legible: false, and
    # transcription of real working is character-identical. Do not add it back.
    read = gemma.chat_json(
        messages=[gemma.image_message(
            (
                "You are transcribing a photograph of a page. Report ONLY marks that "
                "are physically present in the image. Do not infer, complete, or "
                "correct anything. If the page is blank, or you cannot see "
                "handwriting, say so and set legible to false -- never invent "
                "plausible content.\n"
                "Return JSON with keys:\n"
                "  transcription: every written line you can actually see, in order, "
                "joined by ' ; ', or an empty string if the page is blank\n"
                "  extracted_answer: the LAST line, copied exactly as written, or an "
                "empty string\n"
                "  legible: true only if handwritten working is clearly visible and "
                "readable"
            ),
            img,
        )],
        schema=schemas.TRANSCRIBE_PHOTO,
    )
    transcription = read["transcription"]
    extracted = read["extracted_answer"] or grading.last_line(transcription)

    # Guard before marking. A misread photo scored as "wrong" would blame the
    # learner for our OCR failure and drop a concept score on phantom evidence,
    # so an unusable read asks for a retake and leaves the profile untouched.
    usable, reason = grading.transcription_is_usable(transcription, extracted)
    if not usable or not read.get("legible", True):
        detail = reason or "the handwriting could not be made out"
        return jsonify({
            "status": "unreadable",
            "extracted_answer": extracted,
            "correct": False,
            "error_line": "none",
            "explanation": (
                f"I could not mark this — {detail}. Nothing has been recorded "
                "against your profile. Try again with the page flat, filling the "
                "frame, in good light."
            ),
            "concept_understood": False,
            "transcription": transcription,
            "weak_concepts": db.get_profile(LEARNER)["weak_concepts"],
        })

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
        "status": "graded",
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
    if not isinstance(p.get("current_task"), str) or not p["current_task"].strip():
        return _json_error("Check in with a current task before completing a step.", 409)
    db.bump_streak(p)
    db.save_profile(p)
    return jsonify({"streak_count": p["streak_count"], "last_completed_at": p["last_completed_at"]})


@app.errorhandler(gemma.ModelServiceError)
def model_service_error(error):
    app.logger.warning("Model request failed: %s", error.reason, exc_info=True)
    if error.reason == "timeout":
        return _json_error("The model took too long to respond. Try again.", 504)
    return _json_error("The model is unavailable right now. Try again.", 503)


@app.errorhandler(404)
def not_found(_error):
    return _json_error("API route not found.", 404)


@app.errorhandler(405)
def method_not_allowed(_error):
    return _json_error("That request method is not allowed.", 405)


@app.errorhandler(RequestEntityTooLarge)
def request_too_large(_error):
    return _json_error("The upload is too large. Use an image under 10 MiB.", 413)


@app.errorhandler(Exception)
def unexpected_api_error(error):
    if app.debug:
        raise error
    app.logger.exception("Unexpected request failure")
    return _json_error("The request could not be completed. Try again.", 500)


if __name__ == "__main__":
    # 127.0.0.1 only: Nginx Proxy Manager (host-networked) reaches it directly,
    # so no ufw / Oracle security-list rule is needed. 9090 is Cockpit -> use 8090.
    port = int(os.environ.get("PORT", "8090"))
    host = os.environ.get("HOST", "127.0.0.1")
    debug = os.environ.get("FLASK_DEBUG", "").lower() in {"1", "true", "yes"}
    app.run(host=host, port=port, debug=debug)
