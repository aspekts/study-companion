"""Deterministic answer matching -- the part we refuse to let the model do.

Probe findings (probe_vision_prompt.py / probe_stage2.py) that drove this split:

* Gemma 4 transcribes handwritten working accurately and consistently.
* Asked in the SAME call whether the work is correct, it answered
  `concept_understood: true` on working that reached the wrong answer.
* Asked to audit a transcription line by line, it invented a mistake in
  *correct* working 3 times out of 3 -- i.e. it would tell a learner who got it
  right that they got it wrong.

So the model reads, and this module judges. Correctness is decided here by
string/number comparison against the hand-verified answer in questions.py, and
Gemma is only asked WHERE the mistake is once we already know one exists.
"""
from fractions import Fraction

# Unicode a phone keyboard or OCR pass can produce, mapped to ASCII.
_CHAR_FIXES = {
    "−": "-",   # minus sign
    "–": "-",   # en dash
    "—": "-",   # em dash
    "×": "*",   # multiplication sign
    "÷": "/",   # division sign
    "⁄": "/",   # fraction slash
}


def _norm(text: str) -> str:
    """Lowercase, strip whitespace/decoration, and ASCII-ify a written answer."""
    s = str(text).strip().lower()
    for bad, good in _CHAR_FIXES.items():
        s = s.replace(bad, good)
    s = s.replace("$", "").replace("\\", "").rstrip(".")
    return "".join(s.split())


def _rhs(atom: str) -> str:
    """'x=5' -> '5'. Leaves atoms without a single '=' untouched."""
    return atom.split("=", 1)[1] if atom.count("=") == 1 else atom


def _as_number(atom: str) -> Fraction | None:
    """Parse '11/12', '-3', '0.5' as an exact Fraction; None if not numeric."""
    try:
        return Fraction(atom)
    except (ValueError, ZeroDivisionError):
        return None


def _factors(atom: str) -> tuple[str, ...] | None:
    """'(x+3)(x+4)' -> sorted ('x+3', 'x+4') so factor order stops mattering."""
    if not (atom.startswith("(") and atom.endswith(")") and ")(" in atom):
        return None
    inner = atom[1:-1]
    if "(" in inner.replace(")(", "") or ")" in inner.replace(")(", ""):
        return None  # nested/unbalanced -- don't guess
    return tuple(sorted(inner.split(")(")))


def _atom_match(a: str, b: str) -> bool:
    """Compare one answer fragment, e.g. 'x=4' against 'x = 4'."""
    if a == b:
        return True

    # 'x = 5' should match a bare '5' (learners often write only the value).
    a_rhs, b_rhs = _rhs(a), _rhs(b)
    if a_rhs == b_rhs:
        return True

    a_num, b_num = _as_number(a_rhs), _as_number(b_rhs)
    if a_num is not None and b_num is not None:
        return a_num == b_num          # 11/12 == 22/24, 0.5 == 1/2

    a_fac, b_fac = _factors(a_rhs), _factors(b_rhs)
    if a_fac is not None and b_fac is not None:
        return a_fac == b_fac          # (x+3)(x+4) == (x+4)(x+3)

    return False


def _atoms(answer: str) -> list[str]:
    """Split a multi-part answer ('x = 4, y = 3') into sorted comparable atoms."""
    normalised = _norm(answer)
    parts = [p for p in normalised.replace(";", ",").split(",") if p]
    return sorted(parts) or [normalised]


def answers_match(extracted: str, correct: str) -> bool:
    """True if the learner's written answer means the same as the model answer.

    Handles equivalent fractions, 'x = 5' vs '5', reordered factors and
    reordered simultaneous-equation pairs. Deliberately conservative: anything
    it cannot confidently equate is treated as a mismatch, which routes the
    learner into the (helpful) 'where did it go wrong' path rather than
    falsely congratulating them.
    """
    if not extracted or not correct:
        return False
    a, b = _atoms(extracted), _atoms(correct)
    if len(a) != len(b):
        return False
    return all(_atom_match(x, y) for x, y in zip(a, b))


# Phrases the model produces when it cannot actually read the page. Treating any
# of these as an "answer" would mark a learner wrong for our own OCR failure.
_ILLEGIBLE_MARKERS = (
    "unreadable", "illegible", "cannot read", "can't read", "unable to read",
    "not clear", "unclear", "no working", "nothing written", "blank", "n/a",
    "not visible", "cannot determine", "no answer",
)


def transcription_is_usable(transcription: str, extracted: str) -> tuple[bool, str]:
    """Decide whether a transcription is solid enough to mark. Returns (ok, reason).

    A misread photo must NOT flow into answers_match(): it would score as wrong,
    tell the learner they made a mistake they did not make, and permanently drop
    the concept confidence on phantom evidence. When in doubt we ask for a
    retake, which costs 20 seconds; the alternative costs the learner's trust.
    """
    text = _norm(transcription)
    answer = _norm(extracted)

    if not text or not answer:
        return False, "nothing was read from the photo"

    for marker in _ILLEGIBLE_MARKERS:
        flat = marker.replace(" ", "")
        if flat in answer or flat in text:
            return False, "the handwriting could not be made out"

    # Algebra working always carries a digit or a variable. Prose ("the student
    # has written some working") carries neither in this normalised form.
    if not any(c.isdigit() for c in text) and "x" not in text:
        return False, "no mathematical working was found in the photo"

    # A copied final line is short. Anything long means the model narrated the
    # image instead of transcribing it, so we cannot trust the extracted answer.
    if len(answer) > 60:
        return False, "the final answer could not be identified clearly"

    return True, ""


def last_line(transcription: str, fallback: str = "") -> str:
    """Last non-empty line of a ' ; '-joined transcription."""
    parts = [p.strip() for p in str(transcription).split(";") if p.strip()]
    return parts[-1] if parts else fallback


if __name__ == "__main__":
    CASES = [
        # (extracted, correct, expected)
        ("x = 5", "x = 5", True),
        ("x=5", "x = 5", True),
        ("5", "x = 5", True),
        ("x = 7/3", "x = 5", False),
        ("11/12", "11/12", True),
        ("22/24", "11/12", True),
        ("0.9166", "11/12", False),
        ("(x + 4)(x + 3)", "(x + 3)(x + 4)", True),
        ("(x + 3)(x + 5)", "(x + 3)(x + 4)", False),
        ("y = 3, x = 4", "x = 4, y = 3", True),
        ("x = 4, y = 5", "x = 4, y = 3", False),
        ("x^6", "x^6", True),
        ("x−6", "x^6", False),
        ("x^2 - 2x - 15", "x^2 - 2x - 15", True),
        ("x^2 − 2x − 15", "x^2 - 2x - 15", True),
        ("x^2 + 2x - 15", "x^2 - 2x - 15", False),
        ("", "x = 5", False),
        ("unreadable", "x = 5", False),
    ]
    USABLE_CASES = [
        # (transcription, extracted, expected_usable)
        ("5x - 4 = 2x + 11 ; 3x = 15 ; x = 5", "x = 5", True),
        ("2/3 + 1/4 ; 8/12 + 3/12 ; 11/12", "11/12", True),
        ("", "", False),
        ("5x - 4 = 2x + 11 ; 3x = 15", "", False),
        ("the handwriting is unreadable", "unreadable", False),
        ("5x - 4 = 2x + 11", "I cannot read the final line", False),
        ("the student has written some working on lined paper", "some working", False),
        ("3x = 15 ; x = 5", "the student appears to have concluded that x equals five "
                            "after dividing both sides by three", False),
    ]

    failures = 0
    for extracted, correct, expected in CASES:
        got = answers_match(extracted, correct)
        flag = "ok  " if got == expected else "FAIL"
        if got != expected:
            failures += 1
        print(f"{flag} {extracted!r:24} vs {correct!r:18} -> {got} (expected {expected})")

    print()
    for transcription, extracted, expected in USABLE_CASES:
        got, reason = transcription_is_usable(transcription, extracted)
        flag = "ok  " if got == expected else "FAIL"
        if got != expected:
            failures += 1
        print(f"{flag} usable({extracted!r:34}) -> {got}{' — ' + reason if reason else ''}")

    total = len(CASES) + len(USABLE_CASES)
    print(f"\n{total - failures}/{total} passed")
    raise SystemExit(1 if failures else 0)
