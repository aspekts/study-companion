# Study Companion — Team Ops (GDG Aberdeen "Build with Gemma")

**Deadline: 6pm today (2026-07-26). Code freeze: 15:45.**
Last updated: 12:32 (all times in this file are local/BST — the VPS clock is UTC,
one hour behind, so `date` on the box will disagree).

## Frontend source of truth

Before touching the interface, read these in order:

1. [`DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md) — visual tokens, component contracts,
   responsive behaviour, motion, accessibility, and the Next.js integration.
2. [`.impeccable.md`](.impeccable.md) — confirmed audience, personality, and
   aesthetic context.
3. [`PRD.md`](PRD.md) — product intent and judging narrative.

The approved direction is **Editorial Luxury × Editorial Split**: a warm,
light-first “living study folio” that feels calm, intelligent, and quietly
encouraging. The learner's remembered profile is a quiet context rail; the
active study action is the main workspace.

### Next.js implementation status

The full frontend now exists in `frontend/`:

- `/` — Awwwards-style narrative landing page;
- `/onboarding` — three concise steps that capture the task and familiar
  starting pattern, then explain exactly how those details change the session;
- `/study` — the complete check-in → first move → diagnostic → photograph →
  review → reflection state machine;
- typed Zod validation for every Flask response and a same-origin `/api/*`
  rewrite;
- desktop, tablet, phone, reduced-motion, camera/library, timeout, unreadable
  photograph, and visible confidence-change states.

Auth is deliberately deferred. The demo uses browser-local onboarding context
plus the seeded `demo_user` profile. If real multi-user accounts become part of
the product, use Clerk behind an identity adapter; do not hand-roll JWT auth.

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
| **Test the demo worksheets** — real handwriting is the last unvalidated thing; all grading tests so far used rendered text | Scaffold `frontend/` as the typed Next.js App Router client described in `DESIGN_SYSTEM.md` |
| **Demo narration / script** — rehearse against the real timings above | Build the editorial split shell, memory rail, active folio, and API client first |
| Optional: polish the error-explanation wording (correct but occasionally clumsy) | Connect the check-in → micro-step vertical slice before photo upload |
| Decide the fallback plan if a live photo grades badly on stage | Finish the camera/review flow and verify its file picker on a real phone |
| Rehearse with `e4b`; use `e2b` only if the latency forces the fallback | Exercise empty-input, no-photo, timeout, keyboard, and reduced-motion paths |
| Reset the seed after each shared rehearsal | Re-seed after each independent rehearsal so the expected profile remains intact |

Everything else on the previous list is done: prompt tuning, structured-output
reliability, the hosted route, and the seeded demo profile.

## Frontend teammate handoff

### Architecture boundary

Build a full TypeScript Next.js frontend in `frontend/`. Do not rewrite Flask,
Gemma, grading, questions, or profile persistence in JavaScript.

```text
Cloudflare → Nginx Proxy Manager → Next.js 127.0.0.1:3000
                                      │
                                      └── /api/* rewrite
                                                │
                                                ▼
                                        Flask 127.0.0.1:8090
```

The browser calls `/api/profile`, `/api/checkin`, and the other `/api/*` paths.
`next.config.ts` rewrites them to the existing Flask paths on port 8090. This
keeps one public origin and avoids CORS. The exact rewrite is in
`DESIGN_SYSTEM.md`.

### Scaffold

From the repository root:

```bash
npx create-next-app@latest frontend \
  --typescript \
  --tailwind \
  --eslint \
  --app \
  --src-dir \
  --import-alias '@/*'
```

Then add only the dependencies named in `DESIGN_SYSTEM.md`. Do not install a
large visual component kit and then restyle its defaults.

### Implementation order

1. **Foundation:** approved fonts, OKLCH tokens, spacing, focus treatment,
   reduced motion, and the responsive page shell.
2. **Typed API:** interfaces + Zod schemas for every Flask response; one fetch
   client with non-2xx and invalid-body handling.
3. **First vertical slice:** profile → check-in → micro-step. Test the real
   9–14 second warm-model wait on phone before adding more surface area.
4. **Study flow:** diagnostic sheet → camera/library capture → answer review →
   visible profile update.
5. **Hardening:** empty input, no photo, invalid image, 30-second request,
   timeout/retry, keyboard-only use, and reduced motion.
6. **Deployment:** build and run Next on loopback port 3000, verify
   `/api/health`, then switch only the NPM upstream from 8090 to 3000.

### Non-negotiable UX rules

- One dominant action per stage; do not show four equally loud cards.
- No chat bubbles, neon AI gradients, generic dashboard metric cards, emoji
  icons, confetti, or patronising praise.
- Translate internal labels such as `task_aversion` using the mapping in
  `DESIGN_SYSTEM.md`.
- Show honest model wait copy and elapsed time; never simulate chain-of-thought.
- Keep camera and photo-library paths available on mobile.
- The profile update after grading is the demo payoff—make the before/after
  confidence change unmistakable in text as well as motion.
- Do not claim Gemma generates diagnostic questions or decides correctness.
  Read “How the marking works” below before writing interface copy.

### Cutover safety

- Keep the current Flask template intact as the rollback UI.
- Do not change DNS or the certificate.
- Do not expose ports 3000 or 8090 publicly.
- Do not point NPM at Next until `npm run build`, direct port checks, and
  `http://127.0.0.1:3000/api/health` pass.
- Rollback is one NPM upstream change: `3000 → 8090`.

## What is actually serving the demo (read before debugging anything)

There are **three Flask instances and one Next.js** running at once. Debugging the
wrong one wastes time — a photo 500 was investigated against port 8090 whose log
was silent, because the live traffic never goes there.

| Port | Service | Role |
| --- | --- | --- |
| 3002 | `study-companion-next` | **LIVE** — Next.js, what NPM serves |
| 8093 | `study-companion-api-release` | **LIVE** — Flask backing the Next app |
| 8092 | `study-companion-release` | old release `b8391f9`, rollback only |
| 8090 | `study-companion` | dev Flask from `~/study-companion`, not public |

Public path: Cloudflare → NPM (`/data/nginx/custom/http.conf`) → `127.0.0.1:3002`
→ Next rewrites `/api/*` → `127.0.0.1:8093`.

Releases are per-commit checkouts in `~/study-companion-releases/<sha>/`. **A
`git push` does not deploy.** A new release needs a checkout, `npm run build` in
`frontend/`, and a restart of the two release services.

```bash
# which log matters
sudo journalctl -u study-companion-next -f        # proxy + frontend errors
sudo journalctl -u study-companion-api-release -f # model + grading errors
sudo docker exec nginx_proxy_manager tail -f /data/logs/study-companion_error.log
```

### Timeouts — do not lower these

Photo grading is a genuine 30–70s CPU inference; the public path measures ~31s.
Three separate layers can cut it off, and each has been raised past it:

- **Next rewrite proxy**: default **30s**. This caused a 500 on photo upload
  (`socket hang up`, ECONNRESET) while Flask answered 200 forty seconds later —
  the learner saw a failure for work that had succeeded. Now `proxyTimeout`
  185s in `frontend/next.config.ts`. Requires a rebuild to take effect.
- **Nginx**: global default 90s, raised to 300s for this host. A 72s request had
  only 18s of headroom.
- **Flask → Ollama**: `GEMMA_TIMEOUT=180`. Deliberately the *shortest* of the
  three, so the backend is what decides to give up, never the proxy.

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

# frontend development (after frontend/ has been scaffolded)
cd /home/ubuntu/study-companion/frontend && npm run dev

# frontend release gate
cd /home/ubuntu/study-companion/frontend && npm run lint && npm run build
```
Env overrides: `HOST`, `PORT`, `OLLAMA_URL`, `GEMMA_MODEL`, `GEMMA_TIMEOUT`,
`GEMMA_NUM_PREDICT`, `GEMMA_KEEP_ALIVE`, `FLASK_DEBUG`.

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
