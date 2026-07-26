"""Verified micro-steps -- the questions.py of first moves.

Used when Gemma reaches give_micro_step through native tool-calling. Generating
the step there meant a SECOND model call stacked on the ~14s tool decision, which
measured 32s end to end on this CPU-only box -- too long to hold a room's
attention mid-demo. These are written by us instead, so that path is instant.

The step is still personalised: it is sized to the avoidance type Gemma
classified, and it names the learner's own current weakest concept. What it no
longer does is vary its wording run to run, which for a first move is a cost
worth paying -- "cover the page except question one" does not need to be
freshly generated to work.

/next-step still generates its step with the model, so the main flow keeps
showing Gemma write one; this is the fast path for the decision the model makes
about itself.
"""

MICRO_STEPS = {
    "overwhelm": {
        "micro_step": (
            "Cover the whole page except the first {concept} question. Read only "
            "that question, and write down what it is asking you to find."
        ),
        "nudge_text": (
            "You do not have to see the whole sheet to begin. One uncovered "
            "question is the entire job right now."
        ),
    },
    "task_aversion": {
        "micro_step": (
            "Set a timer for two minutes and write out just the first line of the "
            "first {concept} question. Stop when it goes off, even mid-line."
        ),
        "nudge_text": (
            "Starting is the part you are avoiding, not the maths. Two minutes is "
            "enough to get past it."
        ),
    },
    "low_confidence": {
        "micro_step": (
            "Copy out the first {concept} question, and underneath write one thing "
            "you already know about how to approach it. Do not solve it yet."
        ),
        "nudge_text": (
            "You have handled this kind of question before. Writing down what you "
            "already know is method, not cheating."
        ),
    },
    "perfectionism": {
        "micro_step": (
            "Do the first {concept} question in rough on scrap paper, deliberately "
            "untidily. No ruled margin, and do not rewrite a single line."
        ),
        "nudge_text": (
            "Rough working is not a lesser version of the work. It is where the "
            "thinking is allowed to be messy."
        ),
    },
    "distraction": {
        "micro_step": (
            "Put your phone face down and out of reach, then write the first line "
            "of the first {concept} question before you touch anything else."
        ),
        "nudge_text": (
            "One line first, and the phone is still there afterwards. The gap "
            "between sitting down and starting is the bit worth protecting."
        ),
    },
}

# What an unclassified learner gets: the most common reason a first move stalls.
DEFAULT_TYPE = "task_aversion"


def micro_step_for(avoidance_type, concept_display):
    """One first move, sized to the avoidance type and aimed at their weak concept."""
    entry = MICRO_STEPS.get(avoidance_type) or MICRO_STEPS[DEFAULT_TYPE]
    return {
        "micro_step": entry["micro_step"].format(concept=concept_display.lower()),
        "nudge_text": entry["nudge_text"],
    }
