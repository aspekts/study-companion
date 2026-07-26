# Demo Script — Jotter

Run of show for the live demo at `https://study.aspekts.dev`. Everything here is
against the **National 5 bank** and the deployed release, and every question,
answer and confidence number below has been verified against the actual code —
not transcribed from `demo_content.md`, which predates the bank expansion and no
longer matches what the app serves (see the note at the top of that file).

**Total run: ~3:30.** Roughly 2 minutes of that is the model thinking on a
CPU-only box. Narrate over the waits — the app labels each one with an expected
range and a live elapsed counter, which reads as confidence rather than lag.

---

## 0. Pre-flight (do this before you stand up)

```bash

```

The demo assumes exactly this state:

| Field | Expected | Why it matters |
|---|---|---|
| `topic_area` | `applications` | fractions only exists in this area |
| `fractions` | `0.45` | the drop-and-recover beat needs headroom both ways |
| `seen_questions` | `[]` | empty means the first diagnostic serves `fractions#0` |
| `streak_count` | `5` | the closing screen says "6 study days" after `/complete` |

`fractions` must be the **lowest** confidence in the profile — everything else in
Applications sits at 0.5. That is what makes the diagnostic pick it.

**Restore, if a rehearsal drifts it:**
```bash
cp -a ~/profiles.db.demo-ready ~/study-companion/profiles.db
sudo systemctl restart study-companion-api-release
```

> ⚠️ Restore from `profiles.db.demo-ready` — **not** from `profiles.db.bak-pre-reseed`.
> That one is the snapshot taken *before* fractions was seeded to 0.45, so it
> restores the broken 5% state and the drop-and-recover beat has nowhere to fall.
> An earlier version of this script pointed at it, and a rehearsal duly restored
> the wrong thing.
Re-run the state check above afterwards. **Re-seed after every rehearsal** — a
practice run marks `fractions#0` as seen, and the next diagnostic then serves
`3/5 × 2/3` instead, which will not match your worksheet.

**Keep the model warm.** It is pinned with `keep_alive=8h`, but if the box has
been idle a long while, fire one throwaway request before you present so the
first click is not the one paying a cold load.

---

● The pitch:

  ▎ Jotter is a National 5 Maths coach that gives Gemma the two jobs it's genuinely good
  ▎ at — reading the working in a photo of your page, and reading the pattern in how you avoid
  ▎ starting — and never lets it mark your answer, because we measured that it gets its own answers
  ▎ wrong.

  Tighter, for saying out loud:

  ▎ Gemma reads your handwriting and your habits. It never marks your maths — because we measured
  ▎ that it gets its own answers wrong.

  Why this beats the field: on identical tracks with an identical model, everyone will demo Gemma
  being clever. This is the only pitch that demos knowing precisely where it isn't — and it's the
  one claim a judge can't make about their own build without having done the measurement. It also
  front-loads your evidence rather than your features: the blank page that came back with fully
  invented working and legible: true, the correct working it "found" a mistake in 3 runs out of 3,
  the plausible questions with wrong answer keys. That's the hook — the restraint is the product.

  It also covers both tracks in one breath: handwriting → Personalisation, habits → Motivation &
  Habits.

  If someone pushes back with "so it's barely using the model" — the follow-up sentence is: four
  things are Gemma — classifying how you avoid, routing your topic, choosing which tool to run, and
  reading the page; what's deterministic is only the part where being wrong would land on the
  learner.

✻ Cooked for 26s

❯ this is good, but it doesnt really bring in the problem statement, and kind of starts in the
  middle. what we need to do is explain why it is so important, its usefulness against pre
  existing tools, why a local model like gemma against frontier expensive models and so on and so
  forth

● Here's the fuller arc. The core idea was right, it just needed the problem in front of it.

  The 40-second pitch

  ▎ The thing that stops a National 5 student isn't the maths — it's starting. One of our learner's
  ▎ real check-ins reads: "I've opened the worksheet twice and still haven't started." No tool
  ▎ addresses that.
  ▎
  ▎ The tools we have get it backwards. Photomath and its cousins solve the question for you —
  ▎ which rewards the avoidance and removes the struggle that is the learning. School platforms
  ▎ like Sparx have verified questions but no idea why you haven't started, and they mark a typed
  ▎ answer, so they never see your method — only whether you landed on the number. And a general
  ▎ chatbot has no memory of your pattern across days, and will confidently mark correct working
  ▎ wrong.
  ▎
  ▎ Jotter meets the work where it actually happens: on paper. You photograph your
  ▎ working. Gemma reads the handwriting, and reads the pattern in how you avoid starting, and
  ▎ sizes one two-minute first move to that pattern — then it shows you the first line where your
  ▎ method went wrong, not just a red cross. It never marks your answer. A hand-verified bank and
  ▎ deterministic code do that, because we measured that Gemma gets its own answers wrong.
  ▎
  ▎ And it's Gemma, not a frontier model, for the reason that matters most here: this is a child
  ▎ photographing their homework and typing that they feel stupid. That is safeguarding data about
  ▎ a minor, and it never goes to a third party — the whole thing runs on hardware you control, on
  ▎ a free-tier box with no GPU. It costs nothing per student, so the learner who needs it most
  ▎ isn't the one priced out. And frontier scale wouldn't change the design anyway: we don't let
  ▎ any model decide whether a child's maths is right.

  The one-sentence hook (open or close with it)

  ▎ Gemma reads your handwriting and your habits — it never marks your maths, because we measured
  ▎ that it gets its own answers wrong.

  "Why not just use a frontier model?" — the rebuttal

  This is the question you'll get, and it's your strongest ground:

  Frontier scale buys you nothing where we've put the guarantees, and costs you everything where
  the data is sensitive. A bigger model marks wrong less often, not never — and "less often" is not
  a standard you can apply to a 15-year-old's page, because the cost of being wrong lands on them,
  not on us. So the verified bank and the deterministic matcher are required at any model size.
  Once correctness is architectural rather than probabilistic, the only remaining questions are
  privacy, cost and access — and on all three the small local model wins outright.

  The one honest weakness, which you should volunteer before they find it: it's slow — 25 seconds
  to read a page, CPU-only, no GPU. Frame it as the deliberate trade it is: "that's the cost of it
  never leaving the building, and it's paced against three minutes of writing, not against a chat
  window.

---

## 1. Hand-write these two worksheets first

Same question both times. The only difference is the final line — which is the
point: the learner fixes the exact line Gemma pointed at.

### Worksheet A — the miss
Write at the top: `Work out 2/3 + 1/4`

```
2/3 + 1/4
= 8/12 + 3/12
= 11/24
```

- **The error is on line 3, and only line 3.** Numerators are added correctly
  (8 + 3 = 11) but the **denominators are added too** (12 + 12 = 24) instead of
  staying at 12.
- Leads to `11/24`. Correct answer is `11/12`.
- Unambiguous: when adding fractions over a common denominator, the denominator
  does not change. Lines 1 and 2 are both correct, so there is exactly one line
  to find.

### Worksheet A′ — the recovery
Identical, with the last line right:

```
2/3 + 1/4
= 8/12 + 3/12
= 11/12
```

Write both **before** you present, in dark pen, filling the frame. The grader
accepts a leading `=` and spacing variants (`= 11/12`, `11 / 12` all match) —
verified.

---

## 2. Run of show

### Beat 1 — Open `/study` (0:00)
Task is pre-filled with the learner's real current task.

> "This learner has a profile already — five study days, and a history of
> check-ins in their own words. Nothing here is a fresh start."

**Short run:** leave the task text as-is. The frontend skips topic routing when
the task has not changed, saving ~15s.
**Full run:** retype it as `the fractions and percentages worksheet` to show the
routing beat. Verified to route to **Applications** with focus `fractions`.

> ⚠️ If you type a task that routes somewhere else — anything about surds,
> straight lines, quadratics, trigonometry — `set_topic` re-scopes the tracked
> concepts to that area and **fractions drops out of tracking entirely**. The
> rest of the demo then breaks. Both phrases above are verified safe.

### Beat 2 — Check in (0:10 → ~0:50)
Type the check-in (the field's placeholder is this line, so you can read it off):

> "There are five topics I don't get and mocks are in two weeks — I don't even
> know where to start."

Press **Find my first move**. This is the longest wait of the demo: two model
calls on the short run, three on the full run. Talk through it.

> "It is classifying *how* this learner is avoiding, not testing them. And it is
> matching what they typed to the topic areas we hold verified questions for —
> it cannot route them somewhere the question bank cannot follow."

**Appears:** avoidance type with a confidence signal, one sentence of reasoning,
the topic-match proof, then the sized first move and a nudge.

### Beat 3 — Gemma picks the next action (0:50 → ~1:10) ★ new
Scroll to *"Or tell me what you would rather do"*. Type (again, it is the
placeholder):

> "Am I actually getting any better at this?"

Press **Let Gemma decide**.

**Appears:** `Gemma called show_progress — show what has improved`, then the
learner's record and every tracked concept with its confidence.

> "That is native tool-calling. We gave Gemma three tools — serve a verified
> question, make the step smaller, show progress — and it chose. It picks the
> action; the app executes it. It still never writes the maths."

> ⚠️ Use this phrasing, which reliably picks `show_progress`. Asking it to *test
> you* instead calls `serve_practice_question`, which jumps straight to the
> question screen — and the line naming the tool it called only renders on this
> screen, so the proof scrolls away exactly when you want it. Known gap; stick
> to the progress phrasing.

### Beat 4 — The diagnostic (1:10 → 1:15)
Press **I did this**. Instant — no model call.

**Appears:** `Work out 2/3 + 1/4, giving your answer as a fraction in its
simplest form.` and the line *"Selected because Fractions is currently the
lowest-confidence concept at 45%."*

> "The question came out of a hand-verified bank, not the model. Gemma invents
> plausible-looking questions and then gets its own answer wrong — and since
> grading compares against that answer, a wrong answer key would mark a correct
> learner wrong. So the model routes and reads; the bank guarantees."

### Beat 5 — Photograph the miss (1:15 → ~2:00)
Photograph **Worksheet A**. ~25–40s.

**Appears:** the transcription read off the page, `= 11/24` extracted, marked
wrong, the first bad line pinned as `= 11/24`, one sentence naming the mistake,
and **Fractions 45% → 25%**.

> "Two stages, deliberately. Gemma reads the page — that it is genuinely good at.
> Whether the answer is right is decided in ordinary code. And it is only asked
> to find the error *after* we already know there is one: asked to audit correct
> working, it invented a mistake three times out of three."

### Beat 6 — Fix the line (2:00 → ~2:45)
Press **Try the line again**, photograph **Worksheet A′**. Same question.

**Appears:** marked correct, and **Fractions 25% → 45%**.

> "They changed one line — the line it pointed at — and the profile moved."

### Beat 7 — Close the session (2:45 → ~3:30) ★ new
Press **Complete this study step**. Records the day, then fetches the reflection
(~20–25s).

**Appears:** *"What I have learned about you"* — the pattern in how they avoid
starting, quoted from their own check-ins; what has genuinely improved; a closing
line; and *"Next session starts on Fractions, your lowest-confidence concept."*

> "Every number on this screen is computed, not generated. The model is only
> asked for the reading it is actually good at — the pattern across their own
> words. A reflection that miscounted the streak it was congratulating would
> undermine the only thing this screen is for."

---

## 3. Measured latencies

Measured on this box today, warm, `gemma4:e4b`, `think=false`:

| Step | Time | Model calls |
|---|---|---|
| `/topic` (full run only) | 10–17s | 1 |
| check-in → first move | ~25s short run, ~40s full run | 2–3 |
| `/decide` → `show_progress` | 2–15s | 1 |
| `/decide` → `give_micro_step` | ~18s | 1 (step is canned) |
| `/diagnostic` | instant | 0 |
| `/answer-photo` | ~25–40s | 1 read, +1 only if wrong |
| `/reflection` | 22–24s | 1 |

The Next proxy allows 185s and Flask 180s, so the backend always decides to give
up before the proxy does. `think=false` is what makes any of this viable — with
thinking on, each call spends ~650 tokens reasoning first, ~95s a call.

---

## 4. If something goes wrong

| Symptom | What it means | What to do |
|---|---|---|
| "I could not mark this" | Photo unusable; **profile untouched** | Retake, flat and filling the frame. Say this out loud — refusing to guess is the feature |
| Wrong question served | A rehearsal marked `fractions#0` seen | Restore the profile (§0) |
| Fractions missing from the rail | Task routed to another area | Restore, then use a verified phrase (§Beat 1) |
| "The model took too long" (504) | Ollama over 180s | Retry; it is warm on the second attempt |
| `No tool call came back` on the decision line | Model answered in prose | It has already fallen through to a question — carry on, that is the designed fallback |
| Site down | — | `sudo systemctl restart study-companion-api-release study-companion-next` |
| Release is bad | — | Roll back: point both units at `releases/44ae7df`, `daemon-reload`, restart |

---

## 5. Likely judge questions

**"Is Gemma actually doing anything, or is this a lookup table?"**
Four things, all of them the model: classifying how they avoid, routing free text
to a topic area, choosing which tool to run, and reading handwriting off a photo.
What it is deliberately *not* doing is authoring questions or deciding whether
maths is correct — because we measured that it is unreliable at both.

**"Why not let it generate questions? That would scale."**
It produces plausible questions with wrong answer keys. Grading compares the
learner's answer to that key, so a wrong key marks a correct learner wrong. The
failure lands on the learner, which is the one place we will not spend model
uncertainty.

**"How do you know it can't cheat the transcription?"**
The question is deliberately withheld from the transcription prompt. When it was
included, a photo of a *blank page* came back with fully invented working and
`legible: true` — it pattern-completed the question it had been shown.

**"What is the personalisation, concretely?"**
Confidence per concept moving on real evidence, avoidance history in the
learner's own words driving how small the first step is, question rotation so a
repeat visit asks something new, and a closing reflection built from that
history. Changing topic preserves the evidence — routing to statistics is not a
reason to forget they struggle with fractions.
