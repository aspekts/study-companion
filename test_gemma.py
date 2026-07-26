#!/usr/bin/env python3
"""Smoke test for all four Gemma 4 call types used by Study Companion.

Exercises every gemma.chat_json call the app makes (classify avoidance,
micro-step, diagnostic, multimodal photo grading) and validates each
response against the flat schemas in schemas.py -- no jsonschema dep,
just required-key + enum checks.

Run from the project dir (needs the .venv with flask+requests):

    cd /home/ubuntu/study-companion && ./.venv/bin/python test_gemma.py

CPU-only box: each call is timed and its latency printed, because latency
is what matters for the live demo. Exits 0 (skips tests) if the target
model isn't downloaded yet.
"""
import sys
import time
import base64

import gemma
import schemas


# ---------------------------------------------------------------------------
# Minimal validator -- required keys present + enum constraints honoured.
# Deliberately tiny: only flask+requests are installed, no jsonschema.
# ---------------------------------------------------------------------------
def validate(d, schema):
    """Return (ok, errors) for dict `d` against a flat JSON schema dict."""
    errors = []
    if not isinstance(d, dict):
        return False, [f"expected a dict, got {type(d).__name__}"]

    for key in schema.get("required", []):
        if key not in d:
            errors.append(f"missing required key: {key}")

    for key, spec in schema.get("properties", {}).items():
        if key not in d:
            continue
        val = d[key]
        expected = spec.get("type")
        # JSON-schema type -> python type(s)
        type_map = {
            "string": str,
            "number": (int, float),
            "boolean": bool,
            "object": dict,
            "array": list,
        }
        # bool is a subclass of int in python; guard number vs boolean.
        if expected == "number" and isinstance(val, bool):
            errors.append(f"{key}: expected number, got boolean")
        elif expected in type_map and not isinstance(val, type_map[expected]):
            errors.append(f"{key}: expected {expected}, got {type(val).__name__}")

        if "enum" in spec and val not in spec["enum"]:
            errors.append(f"{key}: {val!r} not in allowed values {spec['enum']}")

    return (len(errors) == 0), errors


def nonempty_str(d, key):
    """True if d[key] is a non-empty (stripped) string."""
    return isinstance(d.get(key), str) and bool(d[key].strip())


# ---------------------------------------------------------------------------
# Test image for the multimodal call.
# ---------------------------------------------------------------------------
# A deliberately WRONG bit of algebra: 2x + 3 = 7 solves to x = 2, not x = 5.
# We render it as an image so Gemma has to read it. NOTE: a rendered font is
# only a smoke test -- a real handwritten photo is the true test of the
# multimodal grading path, so re-run this against a phone photo before the demo.
_TEST_QUESTION = "Solve for x: 2x + 3 = 7"
_TEST_CORRECT_ANSWER = "x = 2"
_TEST_HANDWRITING = "2x + 3 = 7\n2x = 4\nx = 5"  # last line is wrong on purpose

# Fallback: a valid 1x1 transparent PNG (used only if PIL is unavailable).
_TINY_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
    "+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


def make_test_image():
    """Return (png_bytes, used_pil). Draw the working with PIL if available."""
    try:
        from PIL import Image, ImageDraw  # guarded: PIL may not be installed
    except Exception:
        return _TINY_PNG, False

    img = Image.new("RGB", (360, 160), "white")
    draw = ImageDraw.Draw(img)
    draw.text((20, 20), _TEST_HANDWRITING, fill="black")
    import io
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue(), True


# ---------------------------------------------------------------------------
# Test runners -- each returns True on PASS, False on FAIL.
# ---------------------------------------------------------------------------
def _timed(fn):
    """Run fn(), return (result, elapsed_seconds, error_or_None)."""
    start = time.perf_counter()
    try:
        result = fn()
        return result, time.perf_counter() - start, None
    except Exception as e:  # noqa: BLE001
        return None, time.perf_counter() - start, e


def _report(name, ok, elapsed, result, extra_errors=None):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}  ({elapsed:.1f}s)")
    if result is not None:
        print(f"       output: {result}")
    for err in (extra_errors or []):
        print(f"       - {err}")
    print()
    return ok


def test_classify():
    """Test 1 -- classify avoidance from a check-in text."""
    raw_text = "I keep opening the worksheet and then just closing it, it's too much."
    task = "GCSE-level algebra: 10 linear-equation practice problems"

    def call():
        return gemma.chat_json(
            messages=[{
                "role": "user",
                "content": (
                    f"A learner said: '{raw_text}'. They are meant to be working on: "
                    f"{task}. Classify their avoidance type as one of: "
                    f"{', '.join(schemas.AVOIDANCE_TYPES)}. "
                    "Return JSON with keys: type, confidence, one_sentence_reason."
                ),
            }],
            schema=schemas.CLASSIFY_AVOIDANCE,
        )

    result, elapsed, err = _timed(call)
    if err is not None:
        return _report("Test 1: classify avoidance", False, elapsed, None, [f"call raised: {err!r}"])
    ok, errors = validate(result, schemas.CLASSIFY_AVOIDANCE)
    # `type` in enum is already covered by validate(); state it explicitly too.
    if ok and result.get("type") not in schemas.AVOIDANCE_TYPES:
        ok = False
        errors.append(f"type {result.get('type')!r} not in AVOIDANCE_TYPES")
    return _report("Test 1: classify avoidance", ok, elapsed, result, errors)


def test_micro_step():
    """Test 2 -- micro-step + nudge generation."""
    def call():
        return gemma.chat_json(
            messages=[{
                "role": "user",
                "content": (
                    "Learner's avoidance type is overwhelm. Their recent weak concepts "
                    "are linear_equations (1), fractions (2), factorising (2). Their task "
                    "is GCSE-level algebra: 10 linear-equation practice problems. Generate "
                    "ONE tiny first step (under 2 minutes of effort) sized specifically to "
                    "overcome overwhelm, and one short, non-generic sentence of encouragement "
                    "that references their actual pattern if relevant. Return JSON with keys: "
                    "micro_step, nudge_text."
                ),
            }],
            schema=schemas.MICRO_STEP,
        )

    result, elapsed, err = _timed(call)
    if err is not None:
        return _report("Test 2: micro-step", False, elapsed, None, [f"call raised: {err!r}"])
    ok, errors = validate(result, schemas.MICRO_STEP)
    for key in ("micro_step", "nudge_text"):
        if ok and not nonempty_str(result, key):
            ok = False
            errors.append(f"{key} must be a non-empty string")
    return _report("Test 2: micro-step", ok, elapsed, result, errors)


def test_diagnostic():
    """Test 3 -- one diagnostic question for the weakest concept."""
    concept = "linear_equations"
    subject = "GCSE-level algebra"

    def call():
        return gemma.chat_json(
            messages=[{
                "role": "user",
                "content": (
                    f"Generate one {subject} question targeting the learner's weakest "
                    f"concept: {concept}. Keep it answerable by hand on paper in under 3 "
                    "minutes. Return JSON with keys: question, concept_tested, correct_answer. "
                    f"concept_tested must be exactly '{concept}'."
                ),
            }],
            schema=schemas.DIAGNOSTIC,
        )

    result, elapsed, err = _timed(call)
    if err is not None:
        return _report("Test 3: diagnostic", False, elapsed, None, [f"call raised: {err!r}"])
    ok, errors = validate(result, schemas.DIAGNOSTIC)
    if ok and result.get("concept_tested") not in schemas.CONCEPTS:
        ok = False
        errors.append(f"concept_tested {result.get('concept_tested')!r} not in CONCEPTS")
    return _report("Test 3: diagnostic", ok, elapsed, result, errors)


def test_grade_photo():
    """Test 4 -- multimodal grading of a handwritten answer image."""
    img_bytes, used_pil = make_test_image()
    print(f"       (test image via {'PIL' if used_pil else 'fallback 1x1 PNG'}, "
          f"{len(img_bytes)} bytes)")

    def call():
        return gemma.chat_json(
            messages=[gemma.image_message(
                (
                    f"This image shows a learner's handwritten working for the question: "
                    f"{_TEST_QUESTION}. Correct answer: {_TEST_CORRECT_ANSWER}. Read the "
                    "working, extract their final answer, identify the specific line where an "
                    "error first occurs (if any, else 'none'), and state whether "
                    "linear_equations is understood. Return JSON with keys: extracted_answer, "
                    "correct, error_line, concept_understood."
                ),
                img_bytes,
            )],
            schema=schemas.GRADE_PHOTO,
        )

    result, elapsed, err = _timed(call)
    if err is not None:
        return _report("Test 4: multimodal grading", False, elapsed, None, [f"call raised: {err!r}"])
    ok, errors = validate(result, schemas.GRADE_PHOTO)
    if ok and not nonempty_str(result, "extracted_answer"):
        ok = False
        errors.append("extracted_answer must be a non-empty string")
    return _report("Test 4: multimodal grading", ok, elapsed, result, errors)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("=== Gemma 4 smoke test ===\n")

    _, detail = gemma.health()
    if "error" in detail:
        print(f"Ollama not reachable: {detail}")
        print("Cannot run smoke test -- is Ollama running at the configured URL?")
        return 1

    target = detail.get("using", gemma.MODEL)
    models = detail.get("models", [])
    print(f"Ollama version: {detail.get('ollama')}")
    print(f"Installed models: {models}")
    print(f"Target model: {target}\n")

    if not detail.get("model_ready", target in models):
        print(f"Model '{target}' not ready yet -- it is not in the installed models list.")
        print("Skipping tests (the model is likely still downloading). Exiting 0.")
        return 0

    print("Model present. Running all four call types...\n")

    results = [
        test_classify(),
        test_micro_step(),
        test_diagnostic(),
        test_grade_photo(),
    ]

    passed = sum(1 for r in results if r)
    print(f"{passed}/4 passed")
    return 0 if passed == 4 else 1


if __name__ == "__main__":
    sys.exit(main())
