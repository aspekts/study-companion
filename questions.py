"""Verified diagnostic question bank (GCSE algebra), keyed by concept.

Why hardcoded and not model-generated: gemma4:e4b reliably produces plausible
questions but gets its OWN 'correct answer' wrong (observed: it returned 7/5 for
3(2x-1)+5=4(x+2) whose real answer is x=3). Grading a photo against a wrong
answer breaks the whole loop, so diagnostics come from this hand-verified bank.
Every answer here was checked by hand. Matches schemas.CONCEPTS.
"""

QUESTION_BANK = {
    "linear_equations": {
        "question": "Solve  5x - 4 = 2x + 11.",
        "correct_answer": "x = 5",
    },
    "fractions": {
        "question": "Work out  2/3 + 1/4,  giving your answer as a fraction in its simplest form.",
        "correct_answer": "11/12",
    },
    "factorising": {
        "question": "Factorise  x^2 + 7x + 12.",
        "correct_answer": "(x + 3)(x + 4)",
    },
    "simultaneous_equations": {
        "question": "Solve the simultaneous equations  x + y = 7  and  2x - y = 5.",
        "correct_answer": "x = 4, y = 3",
    },
    "indices": {
        "question": "Simplify  (x^5 * x^3) / x^2,  leaving your answer as a single power of x.",
        "correct_answer": "x^6",
    },
    "expanding_brackets": {
        "question": "Expand and simplify  (x + 3)(x - 5).",
        "correct_answer": "x^2 - 2x - 15",
    },
}


def get_question(concept):
    """Return {question, concept_tested, correct_answer} for a concept.

    Falls back to the first bank entry if an unknown concept is passed, so the
    endpoint never fails mid-demo.
    """
    entry = QUESTION_BANK.get(concept)
    if entry is None:
        concept, entry = next(iter(QUESTION_BANK.items()))
    return {
        "question": entry["question"],
        "concept_tested": concept,
        "correct_answer": entry["correct_answer"],
    }
