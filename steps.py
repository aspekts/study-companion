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


# The rule behind the mark, shown whether they got it right or wrong. Review
# found the feedback said what went wrong but never why, and a learner meeting a
# topic for the first time needs the rule that generalises.
#
# These are written down rather than generated for the same reason the questions
# are: asked for the rule alongside the error, gemma4 produced a confident
# explanation of a mistake that was not on the page. A rule that is wrong is
# worse than no rule -- the learner will carry it into the exam.
CONCEPT_RULES = {
    # Applications
    "fractions": "To add or subtract fractions, rewrite them over a common "
                 "denominator, then combine only the numerators — the denominator "
                 "stays the same.",
    "percentages": "A percentage change is always taken of the ORIGINAL amount: "
                   "find the percentage, then add it on or take it off.",
    "compound_interest": "Compound interest applies to the new total each year, "
                         "so multiply by the rate repeatedly rather than "
                         "multiplying a single year's interest by the years.",
    "statistics_average": "The mean uses every value, the median is the middle "
                          "value once ordered, and the mode is the most common — "
                          "order the list before you take a median.",
    "statistics_spread": "Quartiles are found from the ordered list; the "
                         "interquartile range is the upper quartile minus the "
                         "lower quartile.",
    "probability": "A probability is the number of ways it can happen over the "
                   "total number of outcomes, and every probability lies between "
                   "0 and 1.",
    "vectors": "Add vectors component by component: the top numbers together and "
               "the bottom numbers together, keeping their signs.",
    # Expressions and formulae
    "surds": "Simplify a surd by pulling out the largest square factor: "
             "root(ab) = root(a) x root(b).",
    "indices": "Multiplying powers of the same base adds the indices; dividing "
               "subtracts them.",
    "scientific_notation": "In scientific notation the first number must be at "
                           "least 1 and less than 10, and the power of ten counts "
                           "the places the point moved.",
    "expanding_brackets": "Every term inside the first bracket multiplies every "
                          "term inside the second, then collect like terms.",
    "factorising": "Factorising reverses expanding, so check your answer by "
                   "multiplying it back out — it must give the original expression.",
    "completing_the_square": "Halve the coefficient of x and square it; that value "
                             "is what you add and subtract to keep the expression "
                             "equal.",
    "algebraic_fractions": "The same rules as ordinary fractions apply: common "
                           "denominators to add, and cancel only whole factors, "
                           "never single terms.",
    "volume": "Check the units before substituting, and use the formula for the "
              "solid you actually have — volumes are cubic units.",
    # Relationships
    "gradient": "Gradient is the change in y divided by the change in x, taken "
                "between the same two points in the same order.",
    "linear_equations": "Whatever you do to one side you must do to the other, "
                        "and a term changes sign when it crosses the equals sign.",
    "inequations": "Solve an inequation like an equation, but reverse the "
                   "inequality sign if you multiply or divide by a negative.",
    "simultaneous_equations": "Eliminate one variable first, find the other, then "
                              "substitute back — and check your pair in BOTH "
                              "original equations.",
    "changing_subject": "Undo the operations in reverse order, doing the same "
                        "thing to both sides at every step.",
    "quadratic_equations": "Set the equation to zero before factorising: a "
                           "product equals zero only when one of its factors is "
                           "zero.",
    "pythagoras": "The hypotenuse is always the longest side and sits opposite "
                  "the right angle — add the squares to find it, subtract to find "
                  "a shorter side.",
    "trigonometry": "Label the sides opposite, adjacent and hypotenuse relative to "
                    "the angle you are using, then pick sin, cos or tan to match.",
    "similarity": "In similar shapes every pair of corresponding sides shares the "
                  "same scale factor; areas scale by its square and volumes by its "
                  "cube.",
}


def rule_for(concept):
    """The rule behind this concept, or '' when we have not written one."""
    return CONCEPT_RULES.get(concept, "")
