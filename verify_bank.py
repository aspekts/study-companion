"""Machine-check every answer in questions.py with sympy.

The whole design rests on the bank's answers being right: photo grading compares
a learner's working against them, so a single wrong answer tells a correct
learner they are wrong and drops their concept confidence on false evidence.
48 answers is far too many to trust to eyeballing, so each carries a `verify`
pair (truth_expression, stated_answer_expression) and this asserts they agree.

Run:  ./.venv/bin/python verify_bank.py
"""
import sympy

import grading
import questions

# Symbols the bank's verify expressions may use.
_NAMES = {name: sympy.Symbol(name) for name in ("x", "y", "a", "t", "u", "v", "r", "C")}
_NAMES.update({
    "solve": sympy.solve, "Eq": sympy.Eq, "sqrt": sympy.sqrt, "pi": sympy.pi,
    "Rational": sympy.Rational, "Matrix": sympy.Matrix, "Mul": sympy.Mul,
    "sin": sympy.sin, "cos": sympy.cos, "tan": sympy.tan, "sorted": sorted,
})


def _evaluate(expression):
    return sympy.sympify(eval(expression, {"__builtins__": {}}, _NAMES))  # noqa: S307


def check(truth_expression, answer_expression):
    """True when the stated answer is mathematically equal to the truth."""
    truth = _evaluate(truth_expression)
    answer = _evaluate(answer_expression)
    # sympify hands back an *immutable* matrix, so test the base class -- an
    # isinstance check against sympy.Matrix silently misses and falls through to
    # scalar subtraction, which never equals 0 for a matrix.
    if isinstance(truth, sympy.MatrixBase) or isinstance(answer, sympy.MatrixBase):
        return sympy.Matrix(truth) == sympy.Matrix(answer)
    difference = sympy.simplify(sympy.expand(truth - answer))
    return difference == 0


def main():
    failures = []
    ungradeable = []
    total = 0
    for concept, entry in questions.QUESTION_BANK.items():
        for index, item in enumerate(entry["questions"]):
            total += 1
            truth_expression, answer_expression = item["verify"]
            try:
                ok = check(truth_expression, answer_expression)
                detail = ""
            except Exception as error:  # noqa: BLE001
                ok, detail = False, f"{type(error).__name__}: {error}"
            if not ok:
                failures.append((questions.question_id(concept, index),
                                 item["correct_answer"], truth_expression, detail))
            # A right answer must survive the grader. If an answer cannot even
            # match ITSELF, grading.py does not understand its format and every
            # learner who gets that question right is marked wrong.
            if not grading.answers_match(item["correct_answer"], item["correct_answer"]):
                ungradeable.append((questions.question_id(concept, index),
                                    item["correct_answer"]))

    areas = {}
    for concept, entry in questions.QUESTION_BANK.items():
        areas.setdefault(entry["area"], []).append(concept)
    for area, concepts in areas.items():
        display = questions.TOPIC_AREAS[area]["display"]
        print(f"{display:28} {len(concepts):2} concepts, "
              f"{sum(len(questions.QUESTION_BANK[c]['questions']) for c in concepts):2} questions")

    if failures:
        print(f"\n{len(failures)} FAILED:")
        for qid, stated, truth_expression, detail in failures:
            print(f"  {qid}: stated {stated!r} vs {truth_expression} {detail}")
    if ungradeable:
        print(f"\n{len(ungradeable)} NOT GRADEABLE (answers_match rejects the answer itself):")
        for qid, stated in ungradeable:
            print(f"  {qid}: {stated!r}")
    print(f"\n{total - len(failures)}/{total} answers verified, "
          f"{total - len(ungradeable)}/{total} gradeable")
    return 1 if failures or ungradeable else 0


if __name__ == "__main__":
    raise SystemExit(main())
