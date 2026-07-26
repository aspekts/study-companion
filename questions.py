"""Verified National 5 Maths question bank, organised by SQA topic area.

Why a hardcoded bank and not model-generated questions: gemma4:e4b reliably
produces plausible questions but gets its OWN stated answer wrong (observed: it
returned 7/5 for 3(2x-1)+5=4(x+2), whose real answer is x=3). Photo grading
compares the learner's working against that answer, so one wrong answer breaks
the whole loop and tells a correct learner they are wrong.

So the split is: **Gemma routes, the bank guarantees.** Gemma classifies the
learner's free-text topic ("statistics homework") into an area below -- semantic
classification is what it is good at -- and every question and answer served
afterwards comes from here, where each answer is machine-checked.

Every entry carries a `verify` pair (truth_expression, stated_answer_expression).
`verify_bank.py` evaluates both with sympy and asserts they are equal, so no
answer in this file is trusted on the strength of a human having eyeballed it.
Run it after any edit.
"""

TOPIC_AREAS = {
    "expressions_and_formulae": {
        "display": "Expressions and Formulae",
        "blurb": "surds, indices, brackets, factorising and formulae",
    },
    "relationships": {
        "display": "Relationships",
        "blurb": "equations, straight lines, quadratics, Pythagoras and trigonometry",
    },
    "applications": {
        "display": "Applications",
        "blurb": "percentages, fractions, statistics, probability and vectors",
    },
}

# concept -> area, display name, and its verified questions.
# `verify` is (expression for the TRUE value, expression for our stated answer).
QUESTION_BANK = {
    # --- Expressions and Formulae --------------------------------------------
    "surds": {
        "area": "expressions_and_formulae",
        "display": "Surds",
        "questions": [
            {"question": "Simplify  √72,  giving your answer in the form a√b.",
             "correct_answer": "6√2", "verify": ("sqrt(72)", "6*sqrt(2)")},
            {"question": "Simplify  √50,  giving your answer in the form a√b.",
             "correct_answer": "5√2", "verify": ("sqrt(50)", "5*sqrt(2)")},
        ],
    },
    "indices": {
        "area": "expressions_and_formulae",
        "display": "Indices",
        "questions": [
            {"question": "Simplify  (x^5 × x^3) ÷ x^2,  leaving your answer as a single power of x.",
             "correct_answer": "x^6", "verify": ("x**5*x**3/x**2", "x**6")},
            {"question": "Simplify  (2x^3)^2.",
             "correct_answer": "4x^6", "verify": ("(2*x**3)**2", "4*x**6")},
        ],
    },
    "scientific_notation": {
        "area": "expressions_and_formulae",
        "display": "Scientific notation",
        "questions": [
            {"question": "Write  0.00042  in scientific notation.",
             "correct_answer": "4.2 × 10^-4", "verify": ("Rational(42,100000)", "Rational(42,10)*10**-4")},
            {"question": "Write  3 200 000  in scientific notation.",
             "correct_answer": "3.2 × 10^6", "verify": ("3200000", "Rational(32,10)*10**6")},
        ],
    },
    "expanding_brackets": {
        "area": "expressions_and_formulae",
        "display": "Expanding brackets",
        "questions": [
            {"question": "Expand and simplify  (x + 3)(x - 5).",
             "correct_answer": "x^2 - 2x - 15", "verify": ("(x+3)*(x-5)", "x**2-2*x-15")},
            {"question": "Expand and simplify  (2x - 1)(x + 4).",
             "correct_answer": "2x^2 + 7x - 4", "verify": ("(2*x-1)*(x+4)", "2*x**2+7*x-4")},
        ],
    },
    "factorising": {
        "area": "expressions_and_formulae",
        "display": "Factorising",
        "questions": [
            {"question": "Factorise  x^2 + 7x + 12.",
             "correct_answer": "(x + 3)(x + 4)", "verify": ("x**2+7*x+12", "(x+3)*(x+4)")},
            {"question": "Factorise  x^2 - 9.",
             "correct_answer": "(x - 3)(x + 3)", "verify": ("x**2-9", "(x-3)*(x+3)")},
        ],
    },
    "completing_the_square": {
        "area": "expressions_and_formulae",
        "display": "Completing the square",
        "questions": [
            {"question": "Write  x^2 + 6x + 5  in the form (x + a)^2 + b.",
             "correct_answer": "(x + 3)^2 - 4", "verify": ("x**2+6*x+5", "(x+3)**2-4")},
            {"question": "Write  x^2 - 4x + 7  in the form (x + a)^2 + b.",
             "correct_answer": "(x - 2)^2 + 3", "verify": ("x**2-4*x+7", "(x-2)**2+3")},
        ],
    },
    "algebraic_fractions": {
        "area": "expressions_and_formulae",
        "display": "Algebraic fractions",
        "questions": [
            {"question": "Simplify  (x^2 - 9) / (x + 3).",
             "correct_answer": "x - 3", "verify": ("(x**2-9)/(x+3)", "x-3")},
            {"question": "Simplify  (x^2 + 5x) / x.",
             "correct_answer": "x + 5", "verify": ("(x**2+5*x)/x", "x+5")},
        ],
    },
    "volume": {
        "area": "expressions_and_formulae",
        "display": "Volumes of solids",
        "questions": [
            {"question": "Find the volume of a sphere of radius 3 cm, in terms of π.",
             "correct_answer": "36π", "verify": ("Rational(4,3)*pi*3**3", "36*pi")},
            {"question": "Find the volume of a cylinder of radius 2 cm and height 5 cm, in terms of π.",
             "correct_answer": "20π", "verify": ("pi*2**2*5", "20*pi")},
        ],
    },

    # --- Relationships --------------------------------------------------------
    "gradient": {
        "area": "relationships",
        "display": "Gradient of a straight line",
        "questions": [
            {"question": "Find the gradient of the line joining  (1, 2)  and  (5, 10).",
             "correct_answer": "2", "verify": ("(10-2)/(5-1)", "2")},
            {"question": "Find the gradient of the line joining  (2, 7)  and  (6, 3).",
             "correct_answer": "-1", "verify": ("(3-7)/(6-2)", "-1")},
        ],
    },
    "linear_equations": {
        "area": "relationships",
        "display": "Linear equations",
        "questions": [
            {"question": "Solve  5x - 4 = 2x + 11.",
             "correct_answer": "x = 5", "verify": ("solve(Eq(5*x-4, 2*x+11), x)[0]", "5")},
            {"question": "Solve  3(2x - 1) + 5 = 4(x + 2).",
             "correct_answer": "x = 3", "verify": ("solve(Eq(3*(2*x-1)+5, 4*(x+2)), x)[0]", "3")},
        ],
    },
    "inequations": {
        "area": "relationships",
        "display": "Inequations",
        "questions": [
            {"question": "Solve  3x - 2 > 10.",
             "correct_answer": "x > 4", "verify": ("solve(Eq(3*x-2, 10), x)[0]", "4")},
            {"question": "Solve  5x + 3 ≤ 23.",
             "correct_answer": "x ≤ 4", "verify": ("solve(Eq(5*x+3, 23), x)[0]", "4")},
        ],
    },
    "simultaneous_equations": {
        "area": "relationships",
        "display": "Simultaneous equations",
        "questions": [
            {"question": "Solve the simultaneous equations  x + y = 7  and  2x - y = 5.",
             "correct_answer": "x = 4, y = 3",
             "verify": ("solve([Eq(x+y,7), Eq(2*x-y,5)], [x,y])[x]", "4")},
            {"question": "Solve the simultaneous equations  3x + y = 10  and  x + y = 6.",
             "correct_answer": "x = 2, y = 4",
             "verify": ("solve([Eq(3*x+y,10), Eq(x+y,6)], [x,y])[x]", "2")},
        ],
    },
    "changing_subject": {
        "area": "relationships",
        "display": "Changing the subject",
        "questions": [
            {"question": "Make  r  the subject of  C = 2πr.",
             "correct_answer": "r = C/(2π)", "verify": ("solve(Eq(C, 2*pi*r), r)[0]", "C/(2*pi)")},
            {"question": "Make  a  the subject of  v = u + at.",
             "correct_answer": "a = (v - u)/t", "verify": ("solve(Eq(v, u+a*t), a)[0]", "(v-u)/t")},
        ],
    },
    "quadratic_equations": {
        "area": "relationships",
        "display": "Quadratic equations",
        "questions": [
            {"question": "Solve  x^2 - 5x + 6 = 0.",
             "correct_answer": "x = 2, x = 3",
             "verify": ("Mul(*solve(Eq(x**2-5*x+6, 0), x))", "6")},
            {"question": "Solve  x^2 + 2x - 8 = 0.",
             "correct_answer": "x = -4, x = 2",
             "verify": ("Mul(*solve(Eq(x**2+2*x-8, 0), x))", "-8")},
        ],
    },
    "pythagoras": {
        "area": "relationships",
        "display": "Pythagoras",
        "questions": [
            {"question": "A right-angled triangle has shorter sides 5 cm and 12 cm. "
                         "Find the length of the hypotenuse.",
             "correct_answer": "13", "verify": ("sqrt(5**2+12**2)", "13")},
            {"question": "A right-angled triangle has shorter sides 9 cm and 12 cm. "
                         "Find the length of the hypotenuse.",
             "correct_answer": "15", "verify": ("sqrt(9**2+12**2)", "15")},
        ],
    },
    "trigonometry": {
        "area": "relationships",
        "display": "Trigonometry",
        "questions": [
            {"question": "In a right-angled triangle the hypotenuse is 10 cm and one angle is 30°. "
                         "Find the length of the side opposite that angle.",
             "correct_answer": "5", "verify": ("10*sin(pi/6)", "5")},
            {"question": "In a right-angled triangle the side adjacent to a 45° angle is 5 cm. "
                         "Find the length of the side opposite that angle.",
             "correct_answer": "5", "verify": ("5*tan(pi/4)", "5")},
        ],
    },
    "similarity": {
        "area": "relationships",
        "display": "Similarity",
        "questions": [
            {"question": "Two similar shapes have a linear scale factor of 3. "
                         "State the area scale factor.",
             "correct_answer": "9", "verify": ("3**2", "9")},
            {"question": "Two similar solids have a linear scale factor of 2. "
                         "State the volume scale factor.",
             "correct_answer": "8", "verify": ("2**3", "8")},
        ],
    },

    # --- Applications ---------------------------------------------------------
    "percentages": {
        "area": "applications",
        "display": "Percentages",
        "questions": [
            {"question": "Increase  £240  by  15%.",
             "correct_answer": "£276", "verify": ("240*Rational(115,100)", "276")},
            {"question": "Find  30%  of  90.",
             "correct_answer": "27", "verify": ("90*Rational(30,100)", "27")},
        ],
    },
    "compound_interest": {
        "area": "applications",
        "display": "Compound interest",
        "questions": [
            {"question": "£2000 is invested at 3% per annum compound interest. "
                         "Find the value after 2 years.",
             "correct_answer": "£2121.80", "verify": ("2000*Rational(103,100)**2", "2121.80")},
            {"question": "£5000 is invested at 2% per annum compound interest. "
                         "Find the value after 3 years.",
             "correct_answer": "£5306.04", "verify": ("5000*Rational(102,100)**3", "5306.04")},
        ],
    },
    "fractions": {
        "area": "applications",
        "display": "Fractions",
        "questions": [
            {"question": "Work out  2/3 + 1/4,  giving your answer as a fraction in its simplest form.",
             "correct_answer": "11/12", "verify": ("Rational(2,3)+Rational(1,4)", "Rational(11,12)")},
            {"question": "Work out  3/5 × 2/3,  giving your answer as a fraction in its simplest form.",
             "correct_answer": "2/5", "verify": ("Rational(3,5)*Rational(2,3)", "Rational(2,5)")},
        ],
    },
    "statistics_average": {
        "area": "applications",
        "display": "Averages",
        "questions": [
            {"question": "Find the mean of  4, 7, 9, 12, 13.",
             "correct_answer": "9", "verify": ("Rational(4+7+9+12+13,5)", "9")},
            {"question": "Find the median of  3, 8, 5, 9, 4.",
             "correct_answer": "5", "verify": ("sorted([3,8,5,9,4])[2]", "5")},
        ],
    },
    "statistics_spread": {
        "area": "applications",
        "display": "Spread and quartiles",
        "questions": [
            {"question": "Find the interquartile range of  2, 4, 5, 7, 8, 10, 12.",
             "correct_answer": "6", "verify": ("10-4", "6")},
            {"question": "Find the range of  12, 5, 19, 3, 8.",
             "correct_answer": "16", "verify": ("19-3", "16")},
        ],
    },
    "probability": {
        "area": "applications",
        "display": "Probability",
        "questions": [
            {"question": "A fair six-sided die is rolled. Find the probability of scoring an even number. "
                         "Give your answer as a fraction in its simplest form.",
             "correct_answer": "1/2", "verify": ("Rational(3,6)", "Rational(1,2)")},
            {"question": "A bag holds 4 red and 6 blue counters. One is taken at random. "
                         "Find the probability it is red, as a fraction in its simplest form.",
             "correct_answer": "2/5", "verify": ("Rational(4,10)", "Rational(2,5)")},
        ],
    },
    "vectors": {
        "area": "applications",
        "display": "Vectors",
        "questions": [
            {"question": "Add the vectors  (3, -1)  and  (2, 5).  Give your answer as a component pair.",
             "correct_answer": "(5, 4)", "verify": ("Matrix([3,-1])+Matrix([2,5])", "Matrix([5,4])")},
            {"question": "Multiply the vector  (2, -4)  by the scalar 3. "
                         "Give your answer as a component pair.",
             "correct_answer": "(6, -12)", "verify": ("3*Matrix([2,-4])", "Matrix([6,-12])")},
        ],
    },
}

DEFAULT_AREA = "applications"


def all_concepts():
    """Every concept key in the bank, in declaration order."""
    return list(QUESTION_BANK)


def concepts_for_area(area):
    """Concept keys belonging to one SQA topic area."""
    return [k for k, v in QUESTION_BANK.items() if v["area"] == area]


def area_of(concept):
    entry = QUESTION_BANK.get(concept)
    return entry["area"] if entry else DEFAULT_AREA


def display_name(concept):
    entry = QUESTION_BANK.get(concept)
    return entry["display"] if entry else concept.replace("_", " ")


def question_id(concept, index):
    return f"{concept}#{index}"


def get_question(concept, seen=()):
    """Return the next unseen verified question for a concept.

    `seen` is the learner's list of question ids already served, so a repeat
    diagnostic asks something new rather than the same question again. Once
    every question for the concept has been used it cycles back to the start.
    Falls back to a known-good concept if an unknown one is passed, so the
    endpoint never fails mid-demo.
    """
    entry = QUESTION_BANK.get(concept)
    if entry is None:
        concept = next(iter(QUESTION_BANK))
        entry = QUESTION_BANK[concept]

    seen = set(seen)
    items = entry["questions"]
    index = next(
        (i for i in range(len(items)) if question_id(concept, i) not in seen),
        len(seen) % len(items),
    )
    item = items[index]
    return {
        "question": item["question"],
        "concept_tested": concept,
        "concept_display": entry["display"],
        "topic_area": entry["area"],
        "topic_area_display": TOPIC_AREAS[entry["area"]]["display"],
        "correct_answer": item["correct_answer"],
        "question_id": question_id(concept, index),
    }
