# Study Companion

### A National 5 Maths coach built around what Gemma 4 should — and should not — be trusted to do.

**Live demo:** https://study.aspekts.dev · **Model:** `gemma4:e4b`, run locally on CPU

---

## The problem

The thing that stops a National 5 student is not the maths. It is starting. One of our seeded learner's real check-ins reads: *"I have opened the worksheet twice and still have not started."*

Every tool we looked at gets this backwards. Photomath and its cousins solve the question for you, which rewards the avoidance and removes the struggle that is the learning. School platforms have verified question banks but no idea *why* you have not started, and they mark a typed answer, so they never see your method — only whether you landed on the number. A general chatbot has no memory of your pattern across days, and will confidently mark correct working wrong.

Procrastination is not one behaviour. Overwhelm needs the task made smaller. Low confidence needs evidence you can already do part of it. Perfectionism needs permission to be untidy. Distraction needs a two-minute boundary. These need different interventions, and nothing we found distinguishes between them.

## What we built

One evolving learner profile drives everything: avoidance history in the learner's own words, per-concept confidence, streak, questions already seen, and current topic. The same profile that decides how to encourage you decides which question you get.

The loop: check in → get one move under two minutes → answer one verified question on paper → photograph it → the profile moves → a closing reflection reads your pattern back.

## How we use Gemma 4

The hackathon brief names three Gemma 4 capabilities. We use all three, and each does a job that could not be done deterministically.

**1. Local frontier intelligence.** Everything runs on an Oracle A1 instance — 4 CPU cores, no GPU, ~8 tokens/sec. This is a deliberate product decision, not a constraint we tolerated. The user is a child photographing their homework and typing that they feel stupid. That is safeguarding data about a minor, and it never leaves hardware we control. It also costs nothing per student, so the learner who needs it most is not the one priced out.

Making that viable took measurement. Gemma 4's thinking mode spends ~650 tokens reasoning before answering — about 95s per call on this box. With `think=false`, calls drop to ~10s. Ollama issue #15260 reports that `think=false` silently disables the `format` JSON-schema constraint; we tested it on 0.32.4 and it does **not** bite, so we run schema-constrained *and* ~9× faster. We also pin the model with `keep_alive=8h`, because Ollama evicts after 5 minutes idle and reloading costs ~23s — which would otherwise land in the middle of a demo.

**2. Native function calling.** `POST /decide` gives Gemma three real tools — `serve_practice_question(concept)`, `give_micro_step(reason)`, `show_progress()` — and lets it choose. It picks the action; our code executes it. The concept argument is an enum generated from the question bank and scoped to the learner's current topic area, so it cannot name something we hold no questions for. Measured 4/4 correct tool selection at 12–14s across "I can try a surds question now", "there are 30 questions and I can't start", "am I actually getting better?", and "test me on fractions". Arguments are re-validated against the tool's own schema, and a prose reply instead of a call falls through to a practice question rather than stalling.

**3. Multimodal understanding.** The learner works on paper and photographs it. Gemma transcribes the page — genuinely the thing it is best at here.

## The engineering decision that shaped everything

We measured where Gemma 4 fails, and designed around it. Three findings:

- Asked to author questions, it produces plausible ones with **wrong answer keys**. Grading compares the learner's answer to that key, so a wrong key marks a correct learner wrong.
- Given the question in the transcription prompt, a photo of a **blank page** came back with fully invented working and `legible: true`. It pattern-completed the question it had been shown. The question is now deliberately withheld.
- Asked to audit **correct** working, it invented a mistake **3 runs out of 3**.

So the model reads, routes and decides — and never marks. Photo grading is two stages: Gemma transcribes; `grading.py` decides correctness deterministically; and the error-finding call happens *only once we already know the answer is wrong*. The question bank is 48 hand-verified questions across 24 concepts and the three SQA areas, machine-checked by `verify_bank.py` (48/48 answers verified, 48/48 gradeable by our own matcher).

That matcher was real work: National 5 answers arrive as `£276`, `13 cm`, `6√2`, `x ≤ 4`, `(5, 4)`. Two bugs surfaced only by grading rendered photos end to end — learners' final lines start with `=`, and `√` transcribes as the word "root". 68/68 self-tests pass.

We hit this again late. Asked to supply the *rule* behind a mistake alongside the error, latency went 24s → 54s **and** it began blaming correct lines. So the 24 concept rules are written down, guaranteed and free. A wrong rule is worse than no rule: the learner carries it into the exam.

## Architecture

Flask + SQLite + Ollama, served behind Next.js and Nginx Proxy Manager. Deliberately small.

`GET /profile` · `POST /checkin` (classify avoidance) · `POST /topic` (route free text to one SQA area) · `GET /next-step` · `POST /decide` (native tool call) · `POST /diagnostic` · `POST /answer-photo` · `POST /complete` · `GET /reflection` · `GET /health`

Every model call is schema-constrained and validated again in Python before anything reaches the profile. Enums are derived from the bank, never retyped. The profile migrates in place rather than being recreated, because it holds the learner history the whole product is about.

## Reliability

A live demo fails in boring ways, so: blank and oversized check-ins rejected before reaching the model; uploads validated on extension, MIME type, file signature and size; connection failures return 503 and timeouts 504, both as plain sentences with stack traces logged server-side only. The proxy allows 185s and Flask 180s, so the backend always decides to give up first.

The most important behaviour: **an unreadable photo changes nothing.** It asks for a retake and leaves the profile untouched, rather than blaming the learner for our OCR.

## Honest limitations

It is slow — ~24s to read a page, CPU-only. That is the cost of it never leaving the building, and it is paced against three minutes of writing, not a chat window. The model's one-line description of *what* you did wrong is still occasionally misattributed; the rule beneath it is always right. It is one learner and one subject, scoped to be reliable rather than broad.

## Why this matters

Frontier scale would not change the design. A bigger model marks wrong *less often*, not never — and "less often" is not a standard you apply to a fifteen-year-old's page, because the cost lands on them. Once correctness is architectural rather than probabilistic, the remaining questions are privacy, cost and access, and on all three the small local model wins outright.

Four things are Gemma: classifying how you avoid, routing your topic, choosing which tool to run, and reading your handwriting. What is deterministic is only the part where being wrong would land on the learner. That restraint is the product.
