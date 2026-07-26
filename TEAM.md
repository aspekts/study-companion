# Study Companion — Team Ops (GDG Aberdeen "Build with Gemma")

**Deadline: 6pm today (2026-07-26). Code freeze: 15:45.**

## Current status
Backend built and verified on `127.0.0.1:8090`. Ollama v0.32.4 and the app run as systemd services. The Cloudflare DNS, wildcard TLS certificate, and Nginx Proxy Manager route for `study.aspekts.dev` are configured and publicly reachable. The configured model must appear in `ollama list` before `/health` reports ready.

## Commands (run from repo root)
```bash
# inspect/restart the hosted service
sudo systemctl status study-companion
sudo systemctl restart study-companion

# run directly during local development
cd /home/ubuntu/study-companion && ./.venv/bin/python app.py

# re-seed the demo_user profile
cd /home/ubuntu/study-companion && ./.venv/bin/python seed.py

# check model readiness
ollama list

# health check
curl -s localhost:8090/health

# start with the faster fallback model
cd /home/ubuntu/study-companion && GEMMA_MODEL=gemma4:e2b ./.venv/bin/python app.py
```
Env overrides: `HOST`, `PORT`, `OLLAMA_URL`, `GEMMA_MODEL`, `GEMMA_TIMEOUT`, `FLASK_DEBUG`.

## Task split (freeze at 15:45)
| Marcus — Gemma integration lead | Teammate — app / ops / frontend |
| --- | --- |
| Prompt tuning in `app.py` | Verify the hosted UI from a phone |
| Structured-output reliability (schema-constrained JSON) | Polish `templates/index.html` profile-reflection UI + streak |
| Prep + photograph handwritten wrong-answer worksheets | Run the server; test reachability from phone |
| Demo narration / script | Exercise empty-input and timeout paths |
|  | Edge cases + `seed.py` refinement |

## Endpoints
`GET /` · `GET /health` · `GET /profile` · `POST /checkin` · `GET /next-step` · `POST /diagnostic` · `POST /answer-photo` · `POST /complete`

## Gotchas
- **NEVER pass `think=false`** to gemma4 in Ollama — it silently disables the `format` (JSON-schema) constraint (Ollama issue #15260). `gemma.py` already avoids this. Don't reintroduce it.
- **Port 9090 = Cockpit.** Do NOT use it. App is on 8090.
- No GPU / CPU-only / no swap (Ampere A1, 4 OCPU / 23GB). Expect slower inference — prefer `gemma4:e2b` fallback if `e4b` is sluggish in the demo.
- Public access uses Cloudflare and NPM; the Flask port remains loopback-only.

## Files
`app.py` (endpoints) · `gemma.py` (Ollama client) · `db.py` (SQLite) · `schemas.py` (JSON schemas + concept list) · `seed.py` · `templates/index.html` · `deploy/` · `requirements.txt`
