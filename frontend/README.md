# Study Companion frontend

The production frontend is a Next.js 16 App Router application implementing the
Editorial Luxury × Editorial Split direction in `../DESIGN_SYSTEM.md`.

## Routes

- `/` — narrative landing page;
- `/onboarding` — concise task + starting-pattern onboarding;
- `/study` — the complete personalised study flow.

The browser calls `/api/*`. `next.config.ts` proxies those requests to the
existing Flask application, so photo uploads and JSON requests remain
same-origin.

## Local development

```bash
cp .env.example .env.local
npm install
npm run dev
```

Set `FLASK_ORIGIN` to the reachable Flask server:

```dotenv
FLASK_ORIGIN=http://127.0.0.1:8090
```

For local UI work against the hosted demo:

```dotenv
FLASK_ORIGIN=https://study.aspekts.dev
```

Do not commit `.env.local`.

## Validation

```bash
npm run lint
npm run build
```

The app uses:

- `next/font` to self-host Literata and Atkinson Hyperlegible Next;
- Motion for reduced-motion-aware scene continuity;
- Phosphor Light icons;
- Zod validation for every Flask response.

## Identity and authentication

The hackathon build intentionally does not require an account. Onboarding
context is stored in the learner’s browser and the Flask API continues to use
the seeded `demo_user` profile.

Do not add hand-rolled JWT authentication. If the product moves beyond a
single-learner demo, add Clerk behind an identity adapter and migrate the Flask
profile key from `demo_user` to the verified Clerk user ID.
