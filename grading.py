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
    "·": "*",   # middle dot
    "÷": "/",   # division sign
    "⁄": "/",   # fraction slash
    "√": "sqrt",
    "root": "sqrt",   # transcribed from handwriting, or typed by the learner
    "π": "pi",
    "≤": "<=",
    "≥": ">=",
    "≠": "!=",
    "²": "^2",
    "³": "^3",
}

# Written on the answer, never part of its value: '£276' and '276' are the same
# answer, and marking the second one wrong is our bug, not the learner's.
_CURRENCY = ("£", "$", "€")

# Units a learner writes after a length/area/volume answer. Longest first so
# 'cm^3' is stripped before 'cm', and 'cm' before 'm'.
_UNITS = ("cm^3", "cm^2", "cm3", "cm2", "m^3", "m^2", "m3", "m2",
          "mm", "cm", "km", "kg", "m", "g")


def _strip_unit(s: str) -> str:
    """'13cm' -> '13'. Only strips when a number is left behind."""
    for unit in _UNITS:
        if s.endswith(unit):
            head = s[: -len(unit)]
            if any(c.isdigit() for c in head):
                return head
    return s


def _norm(text: str) -> str:
    """Lowercase, strip whitespace/decoration, and ASCII-ify a written answer."""
    s = str(text).strip().lower()
    for bad, good in _CHAR_FIXES.items():
        s = s.replace(bad, good)
    s = s.replace("\\", "")
    for symbol in _CURRENCY:
        s = s.replace(symbol, "")
    s = "".join(s.split())
    # A final line copied off the page usually keeps the '=' that carried it:
    # '= (5, 4)'. Leading '=' carries no meaning, and left in place it stops the
    # answer being recognised as a tuple at all.
    if s.startswith("="):
        s = s[1:]
    # Scientific notation written with a letter x for the multiplication sign.
    # Narrow on purpose: 'x10^' never occurs with x as a variable.
    s = s.replace("x10^", "*10^")
    return _strip_unit(s.rstrip("."))


def _split_top_level(s: str, separators: str = ",;") -> list[str]:
    """Split on commas OUTSIDE brackets, so '(5, 4)' stays one piece.

    Splitting blindly turned the vector answer (5, 4) into '(5' and '4)', which
    then compared as two unordered atoms -- a right answer marked wrong.
    """
    parts, depth, buf = [], 0, []
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch in separators and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return [p for p in parts if p]


def _rhs(atom: str) -> str:
    """'x=5' -> '5'. Leaves atoms without a single '=' untouched.

    Inequations keep their whole form: stripping 'x<=4' to '4' would make it
    equal to 'x>=4' and mark a reversed inequality correct.
    """
    if "<" in atom or ">" in atom:
        return atom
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


def _loose(atom: str) -> str:
    """Drop implicit-multiplication punctuation: '6*sqrt(2)' -> '6sqrt2'."""
    return atom.replace("*", "").replace("(", "").replace(")", "")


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

    # Exact-form answers (surds, multiples of pi) get written a dozen ways:
    # 6√2, 6 sqrt 2, 6*sqrt(2). Gated on both sides carrying the symbol so this
    # never loosens ordinary algebra, where dropping brackets would equate
    # (x+3)(x+4) with x+3x+4.
    if _has_symbol(a_rhs) and _has_symbol(b_rhs):
        return _loose(a_rhs) == _loose(b_rhs)

    return False


def _has_symbol(atom: str) -> bool:
    return "sqrt" in atom or "pi" in atom


def _components(normalised: str) -> tuple[str, ...] | None:
    """'(5,4)' -> ('5','4'); a bare numeric pair '5,4' counts too. Else None.

    Coordinate pairs and vector components are ORDERED, so they must not go
    through the order-insensitive atom path -- (5, 4) and (4, 5) are different
    vectors. Anything containing '=' is a multi-part answer like 'x=4, y=3'
    rather than a tuple, and is left to that path.
    """
    inner = normalised
    if inner.startswith("(") and inner.endswith(")"):
        inner = inner[1:-1]
    if "=" in inner:
        return None
    parts = _split_top_level(inner)
    if len(parts) < 2 or any(_as_number(p) is None for p in parts):
        return None
    return tuple(parts)


def _atoms(answer: str) -> list[str]:
    """Split a multi-part answer ('x = 4, y = 3') into sorted comparable atoms."""
    normalised = _norm(answer)
    return sorted(_split_top_level(normalised)) or [normalised]


def answers_match(extracted: str, correct: str) -> bool:
    """True if the learner's written answer means the same as the model answer.

    Handles equivalent fractions, 'x = 5' vs '5', currency and units, surds and
    multiples of pi, inequations, ordered coordinate/vector pairs, reordered
    factors and reordered simultaneous-equation pairs. Deliberately
    conservative: anything it cannot confidently equate is treated as a
    mismatch, which routes the learner into the (helpful) 'where did it go
    wrong' path rather than falsely congratulating them.
    """
    if not extracted or not correct:
        return False

    # The model answer decides the shape. If it is an ordered tuple, the
    # learner's must be one too, and compare component by component in order.
    expected = _components(_norm(correct))
    if expected is not None:
        given = _components(_norm(extracted))
        if given is None or len(given) != len(expected):
            return False
        return all(_atom_match(x, y) for x, y in zip(given, expected))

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

        # --- National 5 answer formats ---------------------------------------
        # Money: the symbol is decoration, the number is the answer.
        ("£276", "£276", True),
        ("276", "£276", True),
        ("2121.8", "£2121.80", True),
        ("£300", "£276", False),
        # Units written after a length.
        ("13 cm", "13", True),
        ("15", "13", False),
        # Surds and multiples of pi, however they are written.
        ("6√2", "6√2", True),
        ("6 sqrt 2", "6√2", True),
        ("6 root 2", "6√2", True),
        # A final line copied straight off the page keeps its leading '='.
        ("= 6 root 2", "6√2", True),
        ("= (5, 4)", "(5, 4)", True),
        ("= (4, 5)", "(5, 4)", False),
        ("6*sqrt(2)", "6√2", True),
        ("5√2", "6√2", False),
        ("36π", "36π", True),
        ("36 pi", "36π", True),
        ("36π cm³", "36π", True),
        ("20π", "36π", False),
        # Vectors and coordinates are ORDERED -- this is the pair that the old
        # comma split mangled into unordered atoms.
        ("(5, 4)", "(5, 4)", True),
        ("(5,4)", "(5, 4)", True),
        ("5, 4", "(5, 4)", True),
        ("(4, 5)", "(5, 4)", False),
        ("(6, -12)", "(6, -12)", True),
        ("(6, 12)", "(6, -12)", False),
        ("9", "(5, 4)", False),
        # Inequations: direction is part of the answer.
        ("x > 4", "x > 4", True),
        ("x>4", "x > 4", True),
        ("x ≤ 4", "x ≤ 4", True),
        ("x <= 4", "x ≤ 4", True),
        ("x ≥ 4", "x > 4", False),
        ("x >= 4", "x ≤ 4", False),
        ("4", "x ≤ 4", False),
        # Scientific notation, with × or a typed x.
        ("4.2 × 10^-4", "4.2 × 10^-4", True),
        ("4.2 x 10^-4", "4.2 × 10^-4", True),
        ("3.2 × 10^6", "4.2 × 10^-4", False),
        # Rearranged formulae and the rest of the bank's shapes.
        ("r = C/(2π)", "r = C/(2π)", True),
        ("C/2π", "r = C/(2π)", True),
        ("a = (v - u)/t", "a = (v - u)/t", True),
        ("(x - 2)^2 + 3", "(x - 2)^2 + 3", True),
        ("(x + 2)^2 + 3", "(x - 2)^2 + 3", False),
        ("x = 3, x = 2", "x = 2, x = 3", True),
        ("x = 3, x = 4", "x = 2, x = 3", False),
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
