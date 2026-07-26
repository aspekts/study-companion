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

# Review asked for feedback that teaches the rule, not just the slip. That was
# tried here first and failed twice over: asking for the rule and the corrected
# line in the same call pushed the response to 54s, AND it started picking the
# wrong line -- it blamed a correct step and explained a mistake that was not
# there. The rule now comes from steps.CONCEPT_RULES, which is guaranteed and
# free; this call is back to the one narrow job the model can do.
FIND_ERROR = {
    "type": "object",
    "properties": {
        "first_error_line": {"type": "string"},
        "explanation": {"type": "string"},
    },
    "required": ["first_error_line", "explanation"],
}

# The closing "what I've learned about you" reflection. The model is asked ONLY
# for the prose it is good at -- naming a behavioural pattern it can read in the
# learner's own words. Every number in the reflection (streak, confidence
# movements, what to do next) is supplied by the caller from the profile, because
# a model that miscounts a streak undermines the one thing the screen is for.
REFLECTION = {
    "type": "object",
    "properties": {
        "pattern_noticed": {"type": "string"},
        "strength": {"type": "string"},
        "closing_line": {"type": "string"},
    },
    "required": ["pattern_noticed", "strength", "closing_line"],
}

# Native tool-calling. Gemma picks WHICH of our verified capabilities to run from
# the learner's own words; the capability itself is ordinary deterministic code,
# and the question it may serve still comes from the hand-verified bank. Same
# bargain as TOPIC_ROUTE, one level up: the model decides the action, not the
# maths.
COACH_TOOL_NAMES = ["serve_practice_question", "give_micro_step", "show_progress"]


def coach_tools(concepts=None):
    """Tool definitions for the coach decision, with the concept enum from the bank.

    `concepts` is normally the learner's routed area rather than the whole bank:
    it keeps the model from offering statistics to someone working on surds, and
    a shorter enum is fewer tokens to decode on a CPU-only box.
    """
    allowed = list(concepts) if concepts else CONCEPTS
    return [
        {"type": "function", "function": {
            "name": "serve_practice_question",
            "description": (
                "Give the learner a practice question from the verified question "
                "bank. Use when they are ready to attempt maths, ask for a "
                "question, or name a concept they want to be tested on."
            ),
            "parameters": {"type": "object", "properties": {
                "concept": {"type": "string", "enum": allowed,
                            "description": "Which concept to test."}},
                "required": ["concept"]}}},
        {"type": "function", "function": {
            "name": "give_micro_step",
            "description": (
                "Give one tiny first action, under two minutes of effort. Use when "
                "the learner is stuck, overwhelmed, avoiding the work, or says "
                "they cannot begin."
            ),
            "parameters": {"type": "object", "properties": {
                "reason": {"type": "string",
                           "description": "Why they need a smaller step, in one "
                                          "short phrase of at most 12 words."}},
                "required": ["reason"]}}},
        {"type": "function", "function": {
            "name": "show_progress",
            "description": (
                "Show the learner their study record and what has improved. Use "
                "when they ask how they are doing, or want reassurance rather "
                "than more work."
            ),
            "parameters": {"type": "object", "properties": {}}}},
    ]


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
