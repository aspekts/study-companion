# Study Companion — Product Requirements Document
**Build with Gemma Aberdeen · GDG on Campus University of Aberdeen · 26 July 2026**
Challenge: *Study Companion — keep learners on track, fight procrastination, actively help learners do work*
Target: Overall Winner (must excel in both Motivation & Habits and Personalisation tracks)
Model family: **Gemma 4** — five shapes: `e2b` / `e4b` (edge, natively multimodal + audio), `12b` (dense multimodal), `26b` (MoE), `31b` (dense). Every judged interaction must route through Gemma 4, not a generic wrapper.

> **Confirmed runtime target (this build):** Oracle Cloud Ampere **A1 free-tier shape — 4 OCPU, 23 GB RAM, ARM64 (aarch64), CPU-only (no GPU), zero swap configured.** Ollama **v0.32.4** installed and running as a systemd service. Primary model: **`gemma4:e4b`**. Fallback: **`gemma4:e2b`**.

---

## 1. Problem Statement

Generic study bots respond to *what* a learner types with generic encouragement or generic questions. They don't know **why** a specific learner is stuck right now, and they don't remember **what** that learner is actually weak at over time. Two learners typing "I don't want to do this" get the same pep talk. Two learners submitting the same wrong answer get the same generic explanation.

**Our thesis:** one underlying mechanism — a per-learner profile that Gemma both reads from and writes to on every interaction — can satisfy both judging tracks simultaneously, because "adaptive interventions that address the emotional side of procrastination" and "identifying weak spots and building a picture of the learner over time" are the same data structure viewed from two angles.

---

## 2. Success Criteria (mapped directly to judging rubric)

| Track | Rubric line | How we hit it |
|---|---|---|
| Motivation & Habits | Streaks, accountability mechanics | Micro-step completion streak, visible in UI |
| Motivation & Habits | Adaptive pacing | Task broken into a next-step sized to the learner's current avoidance type |
| Motivation & Habits | Interventions addressing emotional side of procrastination | Gemma classifies avoidance *type* (not just "stuck") and responds accordingly |
| Personalisation | Adaptation to individual learner | Every generated question/nudge is conditioned on stored profile, not templated |
| Personalisation | Identifying weak spots | Diagnostic micro-questions tag specific concepts as weak in real time |
| Personalisation | Building a picture over time | Profile persists across the session and is visibly reflected back to the learner |
| Overall | Multimodal Gemma use | Photo of handwritten work is a first-class input, not a bolt-on |

---

## 3. Core User Story

> A learner opens the app when they're supposed to be studying but aren't. They check in honestly about how they're feeling about the task. The app doesn't just cheer them on — it figures out *why* they're stuck, gives them a next step sized to that specific blocker, and (if the task is answerable) hands them one diagnostic question. If they answer by photographing handwritten work, the app reads it, spots the actual error, and quietly files that concept as a weak spot. Next time they check in, the app already knows their patterns and starts there.

Single persona, single subject domain for the demo (recommend: **basic algebra / GCSE-level maths** — visually simple to fake convincing handwritten answers for, unambiguous right/wrong, easy for judges to verify at a glance).

---

## 4. System Architecture

```
[Browser: phone or laptop]
   |
   |-- Text check-in ("I keep avoiding the stats homework")
   |-- Photo upload (handwritten answer to diagnostic question)
   v
[Flask/FastAPI app on Oracle VPS]
   |
   |-- POST /checkin      -> Gemma text classification -> avoidance_type, confidence
   |-- GET  /next-step    -> reads profile -> generates sized micro-task + nudge copy
   |-- POST /diagnostic   -> Gemma generates one question from weak-spot-prioritised topic list
   |-- POST /answer-photo -> Gemma multimodal reads image -> extracts answer + reasoning -> grades -> tags concept
   v
[SQLite/Postgres on VPS: learner_profile table]
   |
   |-- avoidance_history[]
   |-- weak_concepts{concept: confidence}
   |-- streak_count, last_completed_at
```

**Model runtime:** Ollama v0.32.4 on the Oracle A1, running **Gemma 4**. Pick the variant on what this box can actually run at demo-safe latency — not on what sounds most impressive. Note the tags are `e2b`/`e4b` (effective 2.3B / 4.5B params), **not** `2b`/`4b`, and the "edge" label does not track download size:

| Variant | Ollama tag | Download | Fit for us (4 OCPU / 23 GB / CPU-only ARM / no swap) |
|---|---|---|---|
| Gemma 4 E2B | `gemma4:e2b` | ~7.2 GB | Fastest, most reliable for a live demo; **same-flag fallback** if e4b latency bites |
| Gemma 4 E4B | `gemma4:e4b` | ~9.6 GB | **Recommended primary** — default `latest` tag, multimodal + audio, 128K ctx, still workable on CPU, better structured-output/vision reliability than e2b |
| Gemma 4 12B | `gemma4:12b` | ~7.6 GB | Dense 12B. Smaller *download* than e4b but far heavier to *run* on CPU — a latency risk live. Optional quality experiment only if e4b is comfortably fast with time to spare |
| Gemma 4 26B | `gemma4:26b` | ~18 GB | **Do not attempt on this shape.** 18 GB model + KV cache + OS + app > 20 GB free RAM, and there is **zero swap** — it will OOM-kill mid-demo. MoE reduces compute-per-token, not memory footprint |
| Gemma 4 31B | `gemma4:31b` | ~20 GB | **Do not attempt.** Server-grade; guaranteed OOM / unusable CPU latency here |

**Decision: pull and test `gemma4:e4b` first (primary); pull `gemma4:e2b` as a same-flag fallback if latency becomes a problem live.** Do not commit to 12B without a timed test, and skip 26B/31B entirely on this box.

Explicitly namecheck **Gemma 4** (not just "Gemma") in your pitch and README — judges are scoring integration with this specific release, and the model card is part of what they're evaluating against.

**Two Gemma 4 call types, same model, using its native capabilities directly:**
1. **Structured classification** (text) — avoidance type, confidence, suggested intervention category. Gemma 4 has genuine **native function-calling** (≈86% tool-calling accuracy vs Gemma 3's ~6.6%), so use native tool calls / Ollama's schema-constrained `format` output rather than prompting "please return JSON". It's more reliable *and* a stronger technical story for judges than prompt-engineered JSON.
2. **Multimodal read** (image + text prompt) — Gemma 4's native multimodal understanding reads the handwritten working directly: extract the final answer and method, identify the first line an error appears, and name the concept being tested → structured output. All five Gemma 4 variants are natively multimodal.

---

## 5. Data Model

```json
learner_profile {
  "learner_id": "uuid, or just 'demo_user' for the hackathon",
  "avoidance_history": [
    {"timestamp": "...", "type": "overwhelm|task_aversion|low_confidence|perfectionism|distraction", "raw_text": "..."}
  ],
  "weak_concepts": {
    "linear_equations": 0.3,
    "fractions": 0.7
  },
  "streak_count": 3,
  "last_completed_at": "timestamp",
  "current_task": "stats homework"
}
```

Confidence scores start neutral (0.5), move down on wrong diagnostic answers for that concept, move up on correct ones. Simple, not statistically rigorous — that's fine, it's a hackathon signal, not a psychometric model.

---

## 6. Prompt Design (draft these before Sunday, test on real examples)

Implement these as **Gemma 4 native function/tool calls** with a defined schema (define `classify_avoidance`, `generate_micro_step`, `generate_diagnostic`, and `grade_photo_answer` tool signatures), or as **Ollama schema-constrained `format` outputs** (pass a Pydantic/Zod JSON schema to the `format` parameter — constrained decoding, no code fences, no stray prose), rather than relying purely on "return this as JSON" instructions. It's more robust against malformed output and gives you a concrete talking point on *how* you integrated Gemma 4, not just that you called it.

> **⚠️ Ollama landmine — do not trip this live:** with `gemma4`, setting `think=false` **silently disables the `format` (JSON-schema) constraint** (Ollama issue #15260). On a CPU-only box you'll be tempted to turn thinking off for speed — that is exactly what breaks structured output, and it fails *silently*. Keep thinking enabled on the classification/grading calls, or validate the JSON schema on *every* response and never assume `format` held.

**Check-in classification prompt (text):**
> "A learner said: '{raw_text}'. They are meant to be working on: {current_task}. Classify their avoidance type as one of: overwhelm, task_aversion, low_confidence, perfectionism, distraction. Return JSON: {type, confidence, one_sentence_reason}."

**Micro-step generation prompt (text, conditioned on profile):**
> "Learner's avoidance type is {type}. Their recent weak concepts are {weak_concepts}. Their task is {current_task}. Generate ONE tiny first step (under 2 minutes of effort) sized specifically to overcome {type}, and one short, non-generic sentence of encouragement that references their actual pattern if relevant. Return JSON: {micro_step, nudge_text}."

**Diagnostic question prompt (text, conditioned on profile):**
> "Generate one {subject} question targeting the learner's weakest concept: {lowest_confidence_concept}. Keep it answerable by hand on paper in under 3 minutes. Return JSON: {question, concept_tested, correct_answer}."

**Multimodal grading prompt (image + text):**
> "This image shows a learner's handwritten working for the question: {question}. Correct answer: {correct_answer}. Read the working, extract their final answer, identify the specific line where an error first occurs (if any), and state whether {concept_tested} is understood. Return JSON: {extracted_answer, correct, error_line, concept_understood}."

Test all four against real inputs *before* the event — structured output reliability is the single biggest technical risk here, not the infra.

---

## 7. MVP Scope (must work end-to-end by 4pm)

**In scope:**
- Text check-in → avoidance classification → sized micro-step + nudge (working, demoable)
- Diagnostic question generation from weak-spot profile
- Photo upload of handwritten answer → Gemma multimodal grading → weak-spot tag update
- Streak counter that increments on completed micro-steps
- Profile visibly reflected back to learner in UI ("we've noticed you tend to avoid starting, not finishing" / "fractions have been tricky the last two sessions")
- One subject domain, hardcoded concept list (5-8 concepts is plenty)

**Explicitly out of scope — do not attempt:**
- User accounts / auth (single demo_user is fine)
- Multiple subjects or subject-agnostic design
- Mobile app / native anything — responsive web page only
- Spaced repetition scheduling, notifications, email/SMS
- Any hardware (Pi, sensors) — VPS + browser only, per your pivot
- Fancy UI polish — clarity over design; a clean, readable page beats an ambitious broken one

---

## 8. Hour-by-Hour Plan (11:00–16:00 dev window)

| Time | Milestone |
|---|---|
| 11:00–11:30 | Confirm VPS access, Ollama running, `gemma4:e4b` pulled and warm. Re-verify prompts against live model on venue network. |
| 11:30–12:30 | Backend skeleton: DB schema live, `/checkin` and `/next-step` endpoints working against real Gemma calls (text-only first) |
| 12:30–13:30 | Frontend check-in flow wired to backend, displaying micro-step + nudge. **First checkpoint: text loop works end-to-end.** |
| 13:30–14:30 | Diagnostic question flow + photo upload + multimodal grading endpoint. This is the highest-risk block — start it with maximum time left, not last. |
| 14:30–15:15 | Profile reflection UI ("here's what we've noticed about you") + streak counter |
| 15:15–15:45 | Bug fixing, edge cases, seed a fake prior session's worth of profile data so the "picture over time" is visible without needing 3 real sessions live |
| 15:45–16:00 | Freeze code. Do not touch anything after this — a working demo beats a marginally-better broken one. |
| 16:00–17:00 | Submission, pitch deck, rehearse demo script |

---

## 9. Team Roles (2–3 people)

- **You (Gemma integration lead):** all four prompts, model runtime on VPS, structured output parsing/validation, JSON schema enforcement.
- **Teammate A (backend/data):** DB schema, endpoints, profile update logic, streak logic.
- **Teammate B (frontend/demo, if you land the third):** check-in UI, photo upload UI, profile reflection screen, and owns rehearsing the live demo narration. If it's just two of you, you take frontend too and keep it deliberately minimal.

---

## 10. Demo Script (aim for under 3 minutes)

1. **Open on the profile screen** for a seeded "returning" user — show it already knows their avoidance pattern and weak concepts from a prior (seeded) session. *This sells "personalisation" instantly without waiting for live history to build.*
2. **Live check-in**: type a real, honest-sounding avoidance statement. Show Gemma's classification and the sized micro-step generated in response — narrate that this isn't a canned message.
3. **Diagnostic question** appears, targeted at their known weak concept — explain it's pulled from the profile, not random.
4. **Photograph a pre-written "wrong" answer** on paper, upload it live. Show Gemma reading the handwriting, locating the actual error, and updating the weak-spot score in real time on the profile screen.
5. **Close on the "picture over time" reflection** — show the concept confidence score visibly shift as a result of what just happened.
6. One sentence close: *"Every nudge and every question this learner sees comes from the same evolving Gemma 4 model of them — that's the whole idea."*

---

## 11. Key Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Structured output unreliable from Gemma 4 | Prefer native function-calling schemas / Ollama `format` schema over free-text JSON prompting; test extensively before Sunday; add retry + regex fallback parsing as a backstop |
| `think=false` silently disables `format` on gemma4 (Ollama #15260) | Keep thinking **enabled** on classification/grading calls; validate JSON schema on every response; never assume `format` held. Decide the latency-vs-reliability tradeoff before the demo, not during |
| e4b too slow on CPU for live demo pacing | Have `gemma4:e2b` pulled and ready as a same-flag swap; decide the cutover point in advance rather than debugging live |
| Multimodal image call slow/fails on VPS | Test end-to-end with real photos before the event; have a pre-captured backup image ready in case live capture misbehaves |
| Trying to run 26B/31B and getting OOM-killed | Do **not** load 26B/31B on this shape — 18–20 GB models, ~20 GB free RAM, zero swap. Stick to e4b/e2b (and only trial 12B with a timed test) |
| VPS network/firewall issues on the day | Confirm Oracle security list allows inbound traffic on your app port *before* Sunday, not during |
| Running out of time on multimodal (highest complexity piece) | Scheduled first in the risk-heavy 13:30–14:30 slot with the most runway left; text-only loop is already a demoable fallback if it doesn't land |
| Judges ask "isn't this just a wrapper?" | Lead with the classification→profile→generation loop + native Gemma 4 tool-calling, not the UI — that's the actual IP |

---

## 12. Pre-Sunday Checklist

- [x] Oracle VPS provisioned, Ollama installed (v0.32.4), running as systemd service
- [ ] `gemma4:e4b` pulled and tested as **primary** (`ollama pull gemma4:e4b`)
- [ ] `gemma4:e2b` pulled as **fallback** (`ollama pull gemma4:e2b`)
- [ ] (Optional) `gemma4:12b` pulled and timed as a quality experiment — **only** if e4b is comfortably fast; do NOT pull 26B/31B on this shape
- [ ] VPS firewall/security list allows your app's port inbound
- [ ] All four prompts drafted and tested against real sample inputs, structured output verified reliable (with thinking enabled)
- [ ] DB schema scripted (not hand-built on the day)
- [ ] Seed data for "returning user" profile prepared in advance
- [ ] Pre-written wrong-answer worksheet photographed and ready as backup demo input
- [ ] Roles confirmed with both/all teammates
