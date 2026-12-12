# Jotter

🥇 **Winner, Build with Gemma hackathon, GDG on Campus University of Aberdeen 2026.**

Jotter is a Gemma 4-powered learning coach built for the GDG on
Campus University of Aberdeen Build with Gemma hackathon on 26 July 2026.

It maintains one evolving learner profile that powers both sides of the
experience:

- motivation interventions based on the learner's avoidance pattern;
- personalised diagnostic questions based on concept confidence;
- multimodal grading of photographed handwritten work;
- streaks and profile updates that make progress visible over time.

## Architecture

- Next.js 16 App Router frontend in `frontend/`
- Narrative landing page, tailored onboarding, and complete study flow
- Same-origin `/api/*` proxy from Next.js to the Flask application
- Flask template retained as a low-risk rollback interface
- SQLite learner profile generated locally by `seed.py`
- Ollama running `gemma4:e4b`, with `gemma4:e2b` as a latency fallback
- JSON-schema constrained model responses with application-side validation
- Nginx Proxy Manager and Cloudflare for the hosted demo

## Local setup

Requirements:

- Python 3.12+
- Ollama 0.20+
- enough local memory for the selected Gemma 4 model

```bash
python3 -m venv .venv
./.venv/bin/pip install -r requirements.txt

ollama pull gemma4:e4b
./.venv/bin/python seed.py
./.venv/bin/python app.py
```

The application listens on `127.0.0.1:8090` by default.

Run the frontend separately:

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev
```

Next.js listens on `127.0.0.1:3000` in production and proxies `/api/*` to
Flask. See `frontend/README.md` and `DESIGN_SYSTEM.md`.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `HOST` | `127.0.0.1` | Flask bind address |
| `PORT` | `8090` | Flask bind port |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama API base URL |
| `GEMMA_MODEL` | `gemma4:e4b` | Model tag used for all model calls |
| `GEMMA_TIMEOUT` | `180` | Model request timeout in seconds |
| `FLASK_DEBUG` | unset | Enable Flask debug mode with `1`, `true`, or `yes` |

## Validation

Run syntax checks without loading the model:

```bash
./.venv/bin/python -m py_compile app.py db.py gemma.py schemas.py seed.py test_gemma.py
```

Run the four-call model smoke test:

```bash
./.venv/bin/python test_gemma.py
```

The smoke test covers avoidance classification, micro-step generation,
diagnostic-question generation, and multimodal answer grading.

## API

| Method | Route | Purpose |
| --- | --- | --- |
| `GET` | `/` | Jotter interface |
| `GET` | `/health` | Ollama and configured-model readiness |
| `GET` | `/profile` | Current learner profile |
| `POST` | `/checkin` | Classify an avoidance statement |
| `GET` | `/next-step` | Generate a personalised micro-step |
| `POST` | `/diagnostic` | Serve a weak-concept diagnostic from the verified bank |
| `POST` | `/answer-photo` | Grade photographed handwritten work |
| `POST` | `/complete` | Complete a micro-step and update the streak |

### What the model is and is not asked to do

Gemma 4 is strong at reading a page and at explaining a mistake, and unreliable
at deciding whether an answer is right. We measured both (`probe_vision_prompt.py`,
`probe_stage2.py`) and split the work accordingly:

* `/diagnostic` serves hand-verified questions from `questions.py`. Model-written
  questions came with model-written answers that were wrong.
* `/answer-photo` asks Gemma only to transcribe the photo, never telling it the
  correct answer — when told, it echoed that answer back instead of reading the page.
* `grading.py` decides correctness deterministically against the verified answer.
* Gemma is asked *where* the mistake is only after we know one exists. Asked to
  audit correct working, it invented a mistake in 3 runs out of 3.

## Deployment

The `deploy/` directory contains the systemd unit and Nginx Proxy Manager
custom server block used by the hosted demo. Review the domain, certificate
path, Unix user, and filesystem paths before installing them on another host.

The SQLite database is intentionally ignored. Run `seed.py` after deployment to
create reproducible demo data.
