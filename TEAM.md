# Study Companion — Team Ops (GDG Aberdeen "Build with Gemma")

**Deadline: 6pm today (2026-07-26). Code freeze: 15:45.**
Last updated: 12:32 (all times in this file are local/BST — the VPS clock is UTC,
one hour behind, so `date` on the box will disagree).

## Current status — the demo is live and end-to-end working

`https://study.aspekts.dev` is publicly reachable over HTTPS and serving the app.
Cloudflare DNS, wildcard TLS, and the Nginx Proxy Manager route to `127.0.0.1:8090`
are all done. The app and Ollama v0.32.4 run as systemd services; `/health` reports
`ok: true` with `gemma4:e4b` ready.

Every endpoint works. The full demo loop — check in, get a micro-step, get a
diagnostic question, photograph the working, get it marked — runs start to finish.

**Latency on this CPU-only box** (this is the constraint that shapes everything):

| Call | Time |
| --- | --- |
| Text calls (`/checkin`, `/next-step`) | ~9–14s |
| `/diagnostic` | instant (served from the verified bank, no model call) |
| `/answer-photo`, answer correct | ~25s (one vision call) |
| `/answer-photo`, answer wrong | ~22s (vision + a short text call) |

These hold only while the model is warm — see the eviction gotcha below.

**`gemma4:e2b` fallback is downloaded and verified**: all 6 endpoints pass on it,
and it is roughly twice as fast (warm text ~4.3s, correct-answer photo ~12.7s).
The tradeoff is weaker error localisation — on the same wrong worksheet `e4b`
pointed at the line where the mistake was actually made, `e2b` pointed one line
later and misdescribed it. So: `e4b` for the judged run, `e2b` only if `e4b`
stalls on the day. Correctness marking is unaffected either way — that is decided
in `grading.py`, not by the model.

## What is left

| Marcus — Gemma integration lead | Teammate — app / ops / frontend |
| --- | --- |
| **Test the demo worksheets** — real handwriting is the last unvalidated thing; all grading tests so far used rendered text | **Verify the hosted UI from a phone**, including the camera/file picker on `/answer-photo` |
| **Demo narration / script** — rehearse against the real timings above | Exercise empty-input, no-photo, and timeout paths |
| Optional: polish the error-explanation wording (correct but occasionally clumsy) | Polish the profile-reflection UI + streak display |
| Decide the fallback plan if a live photo grades badly on stage | Re-seed after every rehearsal so the demo opens on the expected scores |

Everything else on the previous list is done: prompt tuning, structured-output
reliability, the hosted route, and the seeded demo profile.

## Commands (run from repo root)
```bash
# inspect/restart the hosted service
sudo systemctl status study-companion
sudo systemctl restart study-companion

# run directly during local development
cd /home/ubuntu/study-companion && ./.venv/bin/python app.py

# re-seed the demo_user profile  (DO THIS AFTER EVERY REHEARSAL --
# grading a photo permanently moves the confidence scores)
cd /home/ubuntu/study-companion && ./.venv/bin/python seed.py

# check model readiness + health
ollama list
curl -s localhost:8090/health

# verify the answer matcher still passes (fast, no model needed)
cd /home/ubuntu/study-companion && ./.venv/bin/python grading.py

# which models are in RAM right now, and when they expire
ollama ps

# SWITCH TO THE FALLBACK MODEL -- unload e4b FIRST (see the RAM gotcha below)
curl -s http://localhost:11434/api/chat \
  -d '{"model":"gemma4:e4b","messages":[],"keep_alive":0}' >/dev/null
sudo systemctl set-environment GEMMA_MODEL=gemma4:e2b   # or edit the unit
cd /home/ubuntu/study-companion && GEMMA_MODEL=gemma4:e2b ./.venv/bin/python app.py
```
Env overrides: `HOST`, `PORT`, `OLLAMA_URL`, `GEMMA_MODEL`, `GEMMA_TIMEOUT`,
`GEMMA_NUM_PREDICT`, `FLASK_DEBUG`.

## Endpoints
`GET /` · `GET /health` · `GET /profile` · `POST /checkin` · `GET /next-step` · `POST /diagnostic` · `POST /answer-photo` · `POST /complete`

## How the marking works — read this before changing `app.py`

We measured what Gemma 4 is and is not good at, and split the work to match.
The probe scripts in the repo are the evidence. **Do not collapse this back into
one "read the photo and mark it" call** — that is what we started with, and it
failed in three separate ways:

1. `/answer-photo` asks Gemma **only to transcribe**, and never tells it the
   correct answer. When we did tell it, it echoed that answer back instead of
   reading the page — a wrong answer graded as correct.
2. `grading.py` decides right/wrong **in Python**, against the hand-verified
   answer. Handles equivalent fractions, `x = 5` vs bare `5`, reordered factors.
   Run `./.venv/bin/python grading.py` for its 18 self-tests.
3. Gemma is asked **where** the mistake is only after we already know one exists.
   Asked to audit *correct* working, it invented a mistake 3 runs out of 3 — it
   would have told a learner who got it right that they got it wrong. Gated this
   way it was exactly right 4/4.
4. `/diagnostic` serves hand-verified questions from `questions.py`, not
   model-generated ones — the model wrote plausible questions with wrong answers
   attached (it gave 7/5 for `3(2x-1)+5=4(x+2)`, where the answer is x = 3).

## Gotchas
- **`think: false` is deliberate and load-bearing — do not remove it.** Ollama
  issue #15260 says it disables the `format` JSON-schema constraint on gemma4.
  We tested that on our 0.32.4 and it is **not** true here: schema output still
  works. It cuts ~650 reasoning tokens per call, taking text calls from ~95s to
  ~7s. Removing it makes the demo unusable. (An earlier version of this file said
  the opposite — that was wrong.) If you upgrade Ollama, re-run `test_gemma.py`
  before trusting the combination again.
- **Ollama evicts an idle model after 5 minutes, and reloading costs ~23s.** A
  quiet spell before the judges arrive would have put that stall in the middle of
  the demo. `gemma.py` now sends `keep_alive` (default `8h`, override with
  `GEMMA_KEEP_ALIVE`) and preloads the model in a background thread at startup.
  Check with `ollama ps` — the configured model should say `8 hours from now`.
- **Do not run both models at once.** 23GB RAM, **no swap**, and the two models
  are 9.4GB + 6.7GB. Pinning both leaves ~2GB free and risks an OOM kill mid-demo.
  Unload `e4b` before starting the app on `e2b` (command above).
- **After a service restart, give it ~90s before the first click.** The preload
  thread is pulling ~9.4GB off disk; a request that lands mid-load queues behind
  it. `ollama ps` showing the model is the all-clear.
- **Port 9090 = Cockpit.** Do NOT use it. App is on 8090.
- No GPU / CPU-only (Ampere A1, 4 OCPU / 23GB). `gemma4:e2b` is the verified
  fallback if `e4b` is sluggish on the day.
- Public access uses Cloudflare and NPM; the Flask port remains loopback-only.
- Grading a photo writes to the profile. Re-seed before the real demo so the
  confidence scores start where the narration expects them.

## Files
`app.py` (endpoints) · `gemma.py` (Ollama client) · `grading.py` (deterministic answer
matching) · `questions.py` (verified question bank) · `db.py` (SQLite) · `schemas.py`
(JSON schemas + concept list) · `seed.py` · `templates/index.html` · `deploy/` ·
`requirements.txt` · `probe_*.py` (the measurements behind the design)
