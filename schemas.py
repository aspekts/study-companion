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
