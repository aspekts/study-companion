"""JSON schemas passed to Ollama's `format` param for constrained decoding.

Kept deliberately simple/flat -- simple schemas are the most reliable per the PRD.

Every list of concepts and topic areas is DERIVED from questions.py, never
retyped here. The enum is what stops the model inventing a topic we hold no
verified questions for: it can only ever route the learner to something the
bank can actually serve.
"""
import questions

CONCEPTS = questions.all_concepts()
TOPIC_AREAS = list(questions.TOPIC_AREAS)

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

# "Gemma routes, the bank guarantees." The learner types what they are actually
# working on ("stats homework, mean and median"); this is the one judgement in
# the whole loop we hand to the model, because semantic classification into a
# fixed enum is what it is genuinely reliable at. It cannot pick an area or a
# concept that is not in the bank, and it is never asked for an ANSWER.
TOPIC_ROUTE = {
    "type": "object",
    "properties": {
        "topic_area": {"type": "string", "enum": TOPIC_AREAS},
        "focus_concept": {"type": "string", "enum": CONCEPTS},
        "one_sentence_reason": {"type": "string"},
    },
    "required": ["topic_area", "focus_concept", "one_sentence_reason"],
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
