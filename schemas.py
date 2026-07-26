"""JSON schemas passed to Ollama's `format` param for constrained decoding.

Kept deliberately simple/flat -- simple schemas are the most reliable per the PRD.
The concept list is hardcoded to one subject (GCSE algebra) for the demo.
"""

CONCEPTS = [
    "linear_equations",
    "fractions",
    "factorising",
    "simultaneous_equations",
    "indices",
    "expanding_brackets",
]

AVOIDANCE_TYPES = [
    "overwhelm",
    "task_aversion",
    "low_confidence",
    "perfectionism",
    "distraction",
]

CLASSIFY_AVOIDANCE = {
    "type": "object",
    "properties": {
        "type": {"type": "string", "enum": AVOIDANCE_TYPES},
        "confidence": {"type": "number"},
        "one_sentence_reason": {"type": "string"},
    },
    "required": ["type", "confidence", "one_sentence_reason"],
}

MICRO_STEP = {
    "type": "object",
    "properties": {
        "micro_step": {"type": "string"},
        "nudge_text": {"type": "string"},
    },
    "required": ["micro_step", "nudge_text"],
}

DIAGNOSTIC = {
    "type": "object",
    "properties": {
        "question": {"type": "string"},
        "concept_tested": {"type": "string", "enum": CONCEPTS},
        "correct_answer": {"type": "string"},
    },
    "required": ["question", "concept_tested", "correct_answer"],
}

# Photo grading is deliberately split in two. Gemma only ever READS the image
# (TRANSCRIBE_PHOTO); whether the answer is right is decided in grading.py, and
# FIND_ERROR is asked only once we already know the answer is wrong. Reason: in
# a single combined call the model marked wrong working as understood, and asked
# to audit correct working it invented a mistake 3 times out of 3.
TRANSCRIBE_PHOTO = {
    "type": "object",
    "properties": {
        "transcription": {"type": "string"},
        "extracted_answer": {"type": "string"},
        # Self-reported legibility. The model is a poor judge of whether maths is
        # CORRECT, but a reasonable judge of whether it can READ the page at all.
        # Cross-checked against heuristics in grading.transcription_is_usable().
        "legible": {"type": "boolean"},
    },
    "required": ["transcription", "extracted_answer", "legible"],
}

FIND_ERROR = {
    "type": "object",
    "properties": {
        "first_error_line": {"type": "string"},
        "explanation": {"type": "string"},
    },
    "required": ["first_error_line", "explanation"],
}

# Kept for test_gemma.py's combined-call regression check; the app no longer
# uses it (see the two schemas above).
GRADE_PHOTO = {
    "type": "object",
    "properties": {
        "extracted_answer": {"type": "string"},
        "correct": {"type": "boolean"},
        "error_line": {"type": "string"},
        "concept_understood": {"type": "boolean"},
    },
    "required": ["extracted_answer", "correct", "error_line", "concept_understood"],
}
