# Study Companion — Demo & Test Content

> ⚠️ **Superseded for the live demo by [DEMO_SCRIPT.md](DEMO_SCRIPT.md).** This
> file predates the National 5 bank expansion and parts of it no longer match
> what the app serves:
>
> - **The worksheets in §3 do not exist in the bank.** Worksheet A is
>   `3/4 − 1/6`, but the bank's fractions questions are `2/3 + 1/4` (`11/12`)
>   and `3/5 × 2/3` (`2/5`). Photo grading marks against the *served* question,
>   so hand-writing Worksheet A would fail against whatever is actually asked.
> - **The confidence figures in §4 are wrong.** Scores move in steps of 0.2, and
>   fractions is seeded at 0.45, so the beat is 45% → 25% → 45%.
> - §2's six concepts are now 24 across three SQA areas; `questions.py` is the
>   source of truth.
>
> The check-in inputs in §1 are still accurate and still used.

Subject domain: **GCSE-level algebra**. Model: Gemma 4.

Avoidance types: `overwhelm`, `task_aversion`, `low_confidence`, `perfectionism`, `distraction`.
Concepts: `linear_equations`, `fractions`, `factorising`, `simultaneous_equations`, `indices`, `expanding_brackets`.

---

## 1. Check-in test inputs

Eight honest, first-person statements for testing classification accuracy and the live demo. Each is labelled with the avoidance type the model is **expected** to return.

| # | Check-in text | Expected type |
|---|---------------|---------------|
| 1 | "There are like five topics I don't get and mocks are in two weeks — I don't even know where to start, so I just close the book." | `overwhelm` |
| 2 | "Every time I open the past paper my brain goes blank. It's all too much to look at at once." | `overwhelm` |
| 3 | "I know I should do the algebra sheet but I keep finding other stuff to do first. I just really don't want to start it." | `task_aversion` |
| 4 | "Honestly maths is so boring and I can't be bothered tonight. I'll do it later, like I always say." | `task_aversion` |
| 5 | "I'm just bad at maths. There's no point me even trying because I'll get it wrong anyway." | `low_confidence` |
| 6 | "Everyone else in class gets this so fast and I feel so stupid. I don't think I'm the kind of person who can do algebra." | `low_confidence` |
| 7 | "If I can't get every question right and write it all out neatly, I don't want to hand it in at all — I'd rather do nothing." | `perfectionism` |
| 8 | "I sit down to revise and I'm on my phone within five minutes. I can't stay focused on it for more than a bit." | `distraction` |

Coverage: overwhelm (1,2), task_aversion (3,4), low_confidence (5,6), perfectionism (7), distraction (8).

---

## 2. Diagnostic question bank

One question per concept. Each has the question, concept, correct answer, and a fully worked solution.

### Q1 — `linear_equations`
**Question:** Solve `5x − 4 = 2x + 11`.
**Answer:** `x = 5`
**Worked solution:**
```
5x − 4 = 2x + 11
5x − 2x = 11 + 4      (subtract 2x from both sides, add 4 to both sides)
3x = 15
x = 15 ÷ 3
x = 5
Check: 5(5) − 4 = 21 and 2(5) + 11 = 21  ✓
```

### Q2 — `fractions`
**Question:** Work out `2/3 + 1/4`, giving your answer as a fraction in its simplest form.
**Answer:** `11/12`
**Worked solution:**
```
Common denominator of 3 and 4 is 12.
2/3 = 8/12
1/4 = 3/12
8/12 + 3/12 = 11/12
11 and 12 share no common factor, so 11/12 is already simplest form.
```

### Q3 — `factorising`
**Question:** Factorise `x² + 7x + 12`.
**Answer:** `(x + 3)(x + 4)`
**Worked solution:**
```
Find two numbers that multiply to 12 and add to 7:
3 × 4 = 12 and 3 + 4 = 7  ✓
So x² + 7x + 12 = (x + 3)(x + 4)
Check: (x + 3)(x + 4) = x² + 4x + 3x + 12 = x² + 7x + 12  ✓
```

### Q4 — `simultaneous_equations`
**Question:** Solve the simultaneous equations `x + y = 7` and `2x − y = 5`.
**Answer:** `x = 4, y = 3`
**Worked solution:**
```
x + y = 7        (1)
2x − y = 5       (2)
Add (1) and (2): the +y and −y cancel:
3x = 12
x = 4
Substitute x = 4 into (1): 4 + y = 7, so y = 3
Check in (2): 2(4) − 3 = 8 − 3 = 5  ✓
```

### Q5 — `indices`
**Question:** Simplify `(x⁵ × x³) ÷ x²`, leaving your answer as a single power of x.
**Answer:** `x⁶`
**Worked solution:**
```
Multiply: add the powers →  x⁵ × x³ = x^(5+3) = x⁸
Divide: subtract the powers →  x⁸ ÷ x² = x^(8−2) = x⁶
```

### Q6 — `expanding_brackets`
**Question:** Expand and simplify `(x + 3)(x − 5)`.
**Answer:** `x² − 2x − 15`
**Worked solution:**
```
Multiply each term (FOIL):
x × x  = x²
x × −5 = −5x
3 × x  = 3x
3 × −5 = −15
Combine: x² − 5x + 3x − 15 = x² − 2x − 15
```

---

## 3. Handwritten "wrong answer" worksheet specs

Hand-write these on paper and photograph them for the multimodal grading demo/backup. Each contains **one deliberate, unambiguous error** at a stated line. Covers the pre-seeded weak concepts (`fractions`, `factorising`) plus `linear_equations`.

### Worksheet A — `fractions` (weak concept, pre-seeded)
**Question to write at top:** `Work out 3/4 − 1/6`

**Write exactly these lines by hand:**
```
Line 1:  3/4 − 1/6
Line 2:  = 9/12 − 2/12
Line 3:  = 7/24
```

- **Deliberate error:** on **Line 3**. Numerators are subtracted correctly (9 − 2 = 7), but the **denominators are added (12 + 12 = 24)** instead of kept as 12.
- **Wrong final answer it leads to:** `7/24`
- **Correct answer:** `7/12`
- **Why it's easy to verify:** when subtracting fractions with the same denominator, the denominator stays the same. 12 must not change.

### Worksheet B — `factorising` (weak concept, pre-seeded)
**Question to write at top:** `Factorise x² + 5x + 6`

**Write exactly these lines by hand:**
```
Line 1:  x² + 5x + 6
Line 2:  Two numbers: multiply to 6, add to 5  →  2 and 3
Line 3:  = (x + 2)(x − 3)
```

- **Deliberate error:** on **Line 3**. The correct pair (2 and 3) is found on Line 2, but one factor is written with the **wrong sign: `−3` instead of `+3`**.
- **Wrong final answer it leads to:** `(x + 2)(x − 3)`
- **Correct answer:** `(x + 2)(x + 3)`
- **Why it's easy to verify:** expanding the written answer gives `(x + 2)(x − 3) = x² − x − 6`, which does not match the original `x² + 5x + 6`.

### Worksheet C — `linear_equations` (third concept)
**Question to write at top:** `Solve 4x − 3 = 2x + 9`

**Write exactly these lines by hand:**
```
Line 1:  4x − 3 = 2x + 9
Line 2:  4x − 2x = 9 − 3
Line 3:  2x = 6
Line 4:  x = 3
```

- **Deliberate error:** on **Line 2**. The `−3` is moved to the right-hand side but its **sign is not changed** — it is written as `− 3` when it should become `+ 3` (giving `9 + 3`).
- **Wrong final answer it leads to:** `x = 3`
- **Correct answer:** `x = 6`  (since `4x − 2x = 9 + 3` → `2x = 12` → `x = 6`)
- **Why it's easy to verify:** substitute `x = 3`: LHS `4(3) − 3 = 9`, RHS `2(3) + 9 = 15` — not equal. `x = 6` gives `21 = 21`.

---

## 4. Suggested live demo sequence (approx. 3 minutes)

Smoothest path. Ends on a weak-concept confidence score visibly moving.

1. **Check-in (0:00–0:30):** Paste **Check-in #1** (`overwhelm`). Show the model classify it as `overwhelm` and generate small, sized micro-steps + a calming nudge ("we'll do one 8-minute question, not the whole sheet").
2. **Diagnostic (0:30–1:00):** App picks a diagnostic targeting the pre-seeded weak concepts. Serve **Q2 (`fractions`)** from the bank so it matches Worksheet A.
3. **Multimodal grade — miss (1:00–2:00):** Photograph **Worksheet A (`fractions`)**. Model reads the handwriting, marks it wrong, and pinpoints the **first error on Line 3** (denominator added). Show the **`fractions` confidence score drop** (e.g. 45% → 30%).
4. **Nudge + retry (2:00–2:40):** Model issues a targeted micro-step nudge ("keep the denominator the same when subtracting"). Learner re-answers `3/4 − 1/6` correctly as `7/12`.
5. **Confidence recovers (2:40–3:00):** Model marks it correct and the **`fractions` confidence score visibly rises** (e.g. 30% → 55%), closing the loop on a weak concept improving on screen.

**Backup branch:** if fractions runs long, swap step 3 for **Worksheet B (`factorising`)** — also a pre-seeded weak concept — and show the `factorising` score moving instead. Worksheet C (`linear_equations`) is the spare if a second multimodal example is requested.
