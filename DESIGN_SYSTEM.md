# Study Companion Design System

**Status:** Frontend source of truth

**Product:** GDG Aberdeen Build with Gemma hackathon app

**Direction:** Editorial Luxury × Editorial Split

**Personality:** Calm, intelligent, quietly encouraging

This document defines the visual language, interaction model, component
contracts, responsive behaviour, accessibility standard, and recommended
Next.js integration for Study Companion. Read it with `PRD.md`,
`.impeccable.md`, and `TEAM.md`.

---

## 1. North star: the living study folio

Study Companion should feel like a beautifully typeset workbook that remembers
the learner between visits. It is not a chatbot, a school portal, or a metrics
dashboard.

The interface has two simultaneous stories:

1. **What can I do in the next two minutes?** — the active study action.
2. **What has the companion learned about me?** — the evolving learner profile.

The visual signature is an editorial split:

- a quiet **memory rail** shows streak, current task, avoidance pattern, and
  concept confidence;
- a larger **work folio** presents exactly one active step;
- completed steps collapse into a concise session ledger rather than remaining
  as four equally loud cards.

The memorable demo moment is the profile changing after a photographed answer.
That transition must be visible, specific, and calm.

### Product truth the UI must preserve

- Gemma 4 classifies the learner's blocker and generates the micro-step.
- Diagnostic questions come from the verified bank and are selected using the
  learner's weakest concept. Do not claim Gemma generated the question.
- Gemma 4 transcribes photographed working and, when needed, explains the first
  error; deterministic Python compares the extracted answer with the verified
  answer.
- Internal labels such as `task_aversion` are never shown without translation.
- Never show chain-of-thought or simulate hidden model reasoning.

---

## 2. Experience principles

### 2.1 Reduce activation energy

One screen, one dominant action. The learner should understand what to do within
three seconds and be able to act with one thumb.

### 2.2 Make memory visible

Personalisation must be demonstrated, not asserted. Use the remembered task,
pattern, weak concept, and prior progress in visible copy near the active step.

### 2.3 Progressive disclosure over dashboard density

The sequence is:

`check in → receive micro-step → answer diagnostic → photograph working → reflect`

Only the current scene is expanded. Completed scenes become compact ledger rows
with edit/revisit actions. Future scenes are suggested but inactive.

### 2.4 Honest waiting

Warm-model text calls take roughly 9–14 seconds and vision calls roughly
22–25 seconds on the VPS. State the expected wait and show elapsed progress
without inventing fake processing stages.

Use:

> Gemma is reading the page. This usually takes about 25 seconds.

Do not use:

> Analysing neurons… Almost there… Performing deep reasoning…

### 2.5 Quiet reward

Completion should feel tactile, not celebratory. Use a restrained check
transition, precise copy, and a visible profile update. No confetti, mascot,
fire emoji, or streak shame.

---

## 3. Brand system

### 3.1 Voice

The companion is observant, non-judgmental, and specific.

| Trait | Write like this | Avoid |
| --- | --- | --- |
| Calm | “Let’s make this smaller.” | “Don’t panic!” |
| Intelligent | “Starting seems to be the hard part today.” | “Our AI detected task aversion.” |
| Encouraging | “Open the first question and underline what it asks.” | “You’ve got this! 🚀” |
| Honest | “I couldn’t read that line clearly. Try a closer photo.” | “Something went wrong.” |
| Specific | “Fractions have been difficult in two recent checks.” | “You need to improve maths.” |

### 3.2 Internal-to-human labels

| Internal value | Learner-facing label | Supporting phrase |
| --- | --- | --- |
| `overwhelm` | Too much at once | “The task feels larger than the first move.” |
| `task_aversion` | Hard to begin | “Starting, rather than finishing, seems to be the friction.” |
| `low_confidence` | Confidence is low | “You may need proof that you can do the first part.” |
| `perfectionism` | Waiting for perfect | “A rough first attempt is the useful next move.” |
| `distraction` | Attention keeps shifting | “The next action needs a smaller boundary.” |

### 3.3 Naming

- Product wordmark: **Study Companion**
- Model provenance: **Adapted with Gemma 4**
- Profile heading: **What I remember**
- Current flow heading: **Today’s study folio**
- Confidence section: **Concepts we’re watching**
- Streak: **3 study days**, not “🔥 3 day streak”

Avoid anthropomorphic claims such as “I watched you” or “I know you.” Prefer “I
remember,” “we’ve noticed,” and “your recent checks suggest.”

---

## 4. Colour

The palette is light-first because learners will use the app beside paper, on a
phone, in varied lighting. Warm paper neutrals lower visual temperature; deep
ink provides authority; verdigris signals adaptation; pencil red is reserved
for corrective feedback.

Use OKLCH tokens. Do not replace them with a blue/purple SaaS palette.

```css
:root {
  color-scheme: light;

  /* Raw palette */
  --paper-0: oklch(0.985 0.008 92);
  --paper-1: oklch(0.965 0.012 92);
  --paper-2: oklch(0.925 0.018 92);
  --paper-3: oklch(0.865 0.022 92);

  --ink-950: oklch(0.205 0.028 163);
  --ink-800: oklch(0.310 0.026 163);
  --ink-650: oklch(0.430 0.022 163);
  --ink-500: oklch(0.565 0.018 163);

  --verdigris-700: oklch(0.410 0.080 165);
  --verdigris-600: oklch(0.490 0.090 165);
  --verdigris-300: oklch(0.790 0.055 165);
  --verdigris-100: oklch(0.925 0.025 165);

  --pencil-700: oklch(0.455 0.145 28);
  --pencil-100: oklch(0.930 0.035 28);
  --ochre-600: oklch(0.590 0.105 72);
  --ochre-100: oklch(0.935 0.035 72);

  /* Semantic tokens */
  --canvas: var(--paper-0);
  --surface: var(--paper-1);
  --surface-muted: var(--paper-2);
  --text-primary: var(--ink-950);
  --text-secondary: var(--ink-650);
  --text-tertiary: var(--ink-500);
  --action: var(--ink-950);
  --action-foreground: var(--paper-0);
  --accent: var(--verdigris-600);
  --accent-soft: var(--verdigris-100);
  --critical: var(--pencil-700);
  --critical-soft: var(--pencil-100);
  --warning: var(--ochre-600);
  --warning-soft: var(--ochre-100);

  --hairline: color-mix(in oklch, var(--ink-950) 12%, transparent);
  --hairline-strong: color-mix(in oklch, var(--ink-950) 22%, transparent);
  --focus-ring: color-mix(in oklch, var(--verdigris-600) 72%, white);
}
```

### Usage rules

- Canvas and paper surfaces carry roughly 60% of visual weight.
- Ink, labels, and hairlines carry roughly 30%.
- Verdigris and feedback colours carry no more than 10%.
- Primary buttons use deep ink, not bright verdigris.
- Never communicate confidence or correctness by colour alone.
- Never use pure black, pure white, gradient text, or neon AI gradients.
- If a dusk theme is added after the hackathon, design it deliberately. Do not
  ship an automatic colour inversion.

---

## 5. Typography

The type system pairs editorial warmth with unusually clear interface text.

- **Display and folio headings:** [`Literata`](https://github.com/googlefonts/literata) variable
- **Body, controls, labels, and numbers:** [`Atkinson Hyperlegible Next`](https://fonts.google.com/specimen/Atkinson+Hyperlegible+Next) variable

`Literata` was built for comfortable long-form screen reading and provides the
physical quality of a contemporary workbook. `Atkinson Hyperlegible Next`
distinguishes easily confused characters, which is valuable for learners,
mathematics, percentages, and small mobile labels.

Reject the reflex choices Fraunces, Newsreader, and Instrument Sans for this
product. They would make the interface resemble a generic editorial template.

Use `next/font/google` so both families are self-hosted by Next.js with no
browser request to Google:

```tsx
import {
  Atkinson_Hyperlegible_Next,
  Literata,
} from "next/font/google";

export const bodyFont = Atkinson_Hyperlegible_Next({
  subsets: ["latin"],
  variable: "--font-body",
  display: "swap",
});

export const displayFont = Literata({
  subsets: ["latin"],
  variable: "--font-display",
  display: "swap",
});
```

### Product type scale

Use fixed rem sizes in the application. The only responsive adjustment is a
smaller folio title below 768px.

| Token | Desktop | Mobile | Line height | Use |
| --- | ---: | ---: | ---: | --- |
| `folio` | 3.5rem | 2.5rem | 1.02 | One page-level statement |
| `title` | 2rem | 1.75rem | 1.12 | Active scene title |
| `heading` | 1.5rem | 1.375rem | 1.2 | Section heading |
| `body-lg` | 1.125rem | 1.0625rem | 1.55 | Prompt and key feedback |
| `body` | 1rem | 1rem | 1.55 | Default copy and controls |
| `small` | 0.875rem | 0.875rem | 1.45 | Supporting details |
| `micro` | 0.6875rem | 0.6875rem | 1.25 | Eyebrows, never paragraphs |

Rules:

- Body copy max width: `68ch`.
- Prompt/question max width: `34ch` in the display face.
- Use tabular numerals for percentages, elapsed seconds, and streak days.
- Eyebrows are uppercase, maximum four words, tracking `0.16em`.
- Never set long passages in uppercase.
- Do not use monospace as an AI/technical motif.

---

## 6. Spacing, radii, depth, and layers

Use a 4px-based semantic spacing system:

```css
:root {
  --space-2xs: 0.25rem; /* 4 */
  --space-xs: 0.5rem;   /* 8 */
  --space-sm: 0.75rem;  /* 12 */
  --space-md: 1rem;     /* 16 */
  --space-lg: 1.5rem;   /* 24 */
  --space-xl: 2rem;     /* 32 */
  --space-2xl: 3rem;    /* 48 */
  --space-3xl: 4rem;    /* 64 */
  --space-4xl: 6rem;    /* 96 */

  --radius-control: 0.875rem;
  --radius-panel: 1.75rem;
  --radius-shell: 2rem;
  --radius-pill: 999px;

  --shadow-lift:
    0 1px 0 color-mix(in oklch, white 82%, transparent),
    0 18px 55px color-mix(in oklch, var(--ink-950) 8%, transparent);

  --z-base: 0;
  --z-sticky: 10;
  --z-overlay: 20;
  --z-tooltip: 30;
}
```

### Double-bezel rule

Use the double-bezel treatment only for the three major physical objects:

1. active work folio;
2. photo capture/review surface;
3. expanded mobile profile summary.

Outer shell:

- `padding: 6px`;
- `border-radius: var(--radius-shell)`;
- subtle paper-2 background;
- hairline ring, never a generic gray border.

Inner core:

- paper-0 or paper-1 background;
- `border-radius: calc(var(--radius-shell) - 6px)`;
- one inset top highlight;
- ambient shadow only when the object is lifted.

Do not place every label, metric, or paragraph in a card. Never nest a complete
card inside another complete card.

---

## 7. Application layout

### Desktop: editorial split

At `min-width: 1024px`:

- max canvas width: `1440px`;
- 12-column grid;
- outer gutter: `clamp(24px, 4vw, 64px)`;
- memory rail: columns 1–4;
- work folio: columns 5–12;
- gap: `clamp(32px, 5vw, 80px)`;
- memory rail may be sticky at `top: 24px`;
- work folio must not be vertically centred; begin near the reading start.

The header is a detached session island, not an edge-to-edge sticky navbar. It
contains the wordmark, model provenance, session state, and one quiet reset
action.

### Tablet

At 768–1023px:

- profile becomes a full-width horizontal summary above the folio;
- show current pattern, weakest concept, and study days;
- expand the full concept list inline, never in a modal.

### Mobile

Below 768px:

- use `min-height: 100dvh`, never `100vh`;
- page gutter: 16px;
- active folio appears first;
- “What I remember” is a native disclosure immediately below the header;
- all major objects are full width;
- remove overlaps, rotations, and desktop sticky positioning;
- place the primary action within comfortable thumb reach;
- keep camera capture, feedback, and profile changes fully available.

Component-level adaptations should use container queries. Viewport breakpoints
are reserved for the page shell.

---

## 8. Flow and screen states

Implement the experience as a small explicit state machine:

```ts
type StudyStage =
  | "check-in"
  | "micro-step"
  | "diagnostic"
  | "photo"
  | "review"
  | "complete";
```

### 8.1 Returning learner / check-in

Show:

- eyebrow: `SESSION 04`;
- folio statement: “Let’s make starting smaller.”
- remembered task, prefilled but editable;
- one generous check-in textarea;
- secondary memory cue: “Last time, starting was the difficult part.”
- primary action: “Find my first move”.

Do not show all future buttons.

### 8.2 Classification and micro-step

The result should read as an editorial annotation, not a diagnostic label:

> **Hard to begin**
>
> Starting, rather than finishing, seems to be the friction today.

Then reveal the micro-step as the most prominent object:

> Open question one and underline the part that tells you what to solve.

Primary action: `I did this`

Secondary action: `Make it smaller`

### 8.3 Diagnostic

The diagnostic question is a clean worksheet fragment:

- concept eyebrow;
- large typeset question;
- instruction: “Work this on paper. It should take under three minutes.”
- no answer input field;
- primary action: `Photograph my working`.

### 8.4 Photo capture

Use a full-width capture well with:

- camera icon in a precise 20px light stroke;
- “Take a clear photo”;
- guidance: “Include every line and keep the page flat.”
- camera action first, file picker second;
- selected-image preview with `Retake` as a text action;
- upload progress separate from model-reading progress.

### 8.5 Review

Correct answer:

- headline: “That holds together.”
- transcription shown as evidence;
- quiet correctness marker;
- concept confidence movement shown with before/after values;
- next action: `Complete this study step`.

Incorrect answer:

- headline: “The first slip is here.”
- transcription first;
- error line visually isolated on a tinted paper strip;
- explanation in one or two sentences;
- next action: `Try this line again`.

Never use a red full-screen state or shame language.

### 8.6 Reflection

After completion:

- animate the study-day number once;
- update the relevant confidence marker;
- show one sentence connecting action to memory:

> Fractions moved from 30% to 50% after today’s check.

This is the closing screen for the demo.

---

## 9. Core components

### `SessionIsland`

Detached top control with wordmark, `Adapted with Gemma 4`, model-ready status,
and reset. No hamburger is needed for the MVP.

### `MemoryRail`

Contains:

- current task;
- learner-facing avoidance pattern;
- study days;
- concept confidence list;
- last-updated cue.

Do not use four metric cards. Treat this as one typeset folio margin.

### `ConfidenceIndex`

Each concept row contains:

- humanised concept name;
- numeric percent;
- one 6px track;
- marker and fill;
- optional change announcement after grading.

Sort weakest first, but avoid danger red for low confidence. Low confidence is
information, not failure.

### `CheckInComposer`

- visible label above each field;
- textarea min height 120px;
- no placeholder-only labels;
- remaining copy should feel optional, not like validation pressure;
- submit on button, not Enter, because Enter belongs to multiline input.

### `ModelStatus`

Use an inline live region with elapsed time:

- `Connecting to Gemma…`
- `Reading your pattern — 6s`
- `Reading the page — usually about 25s`

Do not animate dots indefinitely without text. Provide retry after a timeout.

### `PrimaryAction`

Pill architecture:

- deep-ink body;
- text plus trailing icon in its own circular inner island;
- minimum height 52px;
- active transform `scale(0.98)`;
- icon translates 4px on hover;
- disabled state changes label and cursor, not opacity alone.

### `SecondaryAction`

Text or quiet surface button. Not every action should compete with the primary
button.

### `FolioShell`

The double-bezel wrapper for the active scene. Internal padding:

- 24px mobile;
- 40px tablet;
- 56–72px desktop.

### `SessionLedger`

Completed stages become one-line rows:

`01 Check-in — Hard to begin — Revisit`

Use hairline separators and generous vertical rhythm, not small cards.

### `InlineNotice`

Use full soft background + icon + text. Never use a thick coloured side stripe.

---

## 10. Motion

Motion communicates state and physical continuity. It must never delay the
learner.

```css
:root {
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-out-quart: cubic-bezier(0.25, 1, 0.5, 1);
  --duration-fast: 160ms;
  --duration-base: 320ms;
  --duration-scene: 700ms;
}
```

### Choreography

- Initial shell: memory rail, folio eyebrow, title, then active control; 60ms
  stagger, maximum total 420ms.
- Scene transition: old content fades/raises 8px; new content enters from 16px
  below over 500–700ms.
- Completion: check stroke resolves, button compresses, profile marker advances.
- Confidence update: animate marker transform, not track width.
- Disclosures: animate `grid-template-rows`, never raw height.
- Use `motion/react` or CSS transitions with the defined curves.
- Use `IntersectionObserver` only for content entering from outside the initial
  viewport. Never attach a continuous scroll listener.

Under `prefers-reduced-motion: reduce`:

- remove translations, blur, and stagger;
- retain immediate opacity changes and focus movement;
- never make completion dependent on animation.

No bounce, elastic easing, layout-property animation, decorative parallax, or
large scrolling blur.

---

## 11. Iconography and imagery

- Use Phosphor icons at light weight.
- Default icon size: 18px; action icon: 20px; empty-state illustration: max 32px.
- Use icons only when they add recognition or spatial continuity.
- Do not use Font Awesome, Material icons, thick default Lucide icons, emoji, or
  sparkles as shorthand for AI.
- The product does not need stock photography.
- A fixed, pointer-events-none paper grain at 1.5–2.5% opacity is allowed. It
  must be one tiny texture and must not repaint with scrolling.

---

## 12. Accessibility and trust

Target WCAG 2.2 AA.

- Text contrast: at least 4.5:1; large text: at least 3:1.
- Focus indicator: 2px ring plus 2px offset, never removed.
- Touch target: minimum 44×44px; primary controls 52px high.
- Error summaries use `role="alert"`; model status uses polite `aria-live`.
- Move focus to the newly revealed scene heading after successful transitions.
- Preserve browser zoom and dynamic text.
- Label every form control; never rely on placeholder text.
- Photo input accepts camera and library; do not make camera capture mandatory.
- Show a preview and explicit consent action before upload.
- Announce confidence changes in text, not colour or motion alone.
- Do not use streak loss as punishment or urgency.
- Ensure maths strings remain selectable and readable by screen readers; add
  MathML only if the team can test it.

---

## 13. Next.js frontend architecture

### Recommendation

Build a TypeScript Next.js App Router frontend in `frontend/` and keep Flask as
the model/data API. Run both on loopback behind the existing Nginx Proxy Manager.

```text
Browser
  │
  ▼
Cloudflare → Nginx Proxy Manager :443
                         │
                         ▼
                Next.js 127.0.0.1:3000
                  ├── pages, assets, React UI
                  └── /api/* rewrite
                               │
                               ▼
                      Flask 127.0.0.1:8090
                        ├── Ollama / Gemma 4
                        └── SQLite learner profile
```

Why this shape:

- one public origin, so no CORS configuration;
- Flask endpoints and model code remain unchanged;
- Next owns presentation and interaction only;
- NPM continues to be the single public reverse proxy;
- cutover and rollback are a one-port change in NPM.

### Next rewrite

The browser should call `/api/profile`, `/api/checkin`, and so on. Next proxies
those requests to the existing Flask paths:

```ts
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: "http://127.0.0.1:8090/:path*",
      },
    ];
  },
};

export default nextConfig;
```

Do not put the Ollama URL, model credentials, or VPS address in
`NEXT_PUBLIC_*` variables.

### Suggested frontend stack

- Next.js App Router + TypeScript
- Tailwind CSS for token-backed styling
- `motion/react` for scene transitions
- Phosphor React for light-stroke icons
- TanStack Query for profile and mutation lifecycle
- Zod for runtime validation of Flask responses
- native `FormData` for the photo endpoint
- React `useReducer` for the study-stage state machine

Avoid adding a large component kit. Radix primitives are acceptable for
accessible low-level behaviour, but all visuals must follow this system.

### Directory shape

```text
frontend/
  src/
    app/
      layout.tsx
      page.tsx
      globals.css
      error.tsx
      loading.tsx
    components/
      folio/
        folio-shell.tsx
        session-ledger.tsx
      memory/
        memory-rail.tsx
        confidence-index.tsx
      study/
        check-in-composer.tsx
        micro-step.tsx
        diagnostic-sheet.tsx
        photo-capture.tsx
        answer-review.tsx
      ui/
        action.tsx
        inline-notice.tsx
        model-status.tsx
    lib/
      api/
        client.ts
        schemas.ts
        types.ts
      study-machine.ts
      copy.ts
      fonts.ts
```

### API contracts

Represent every response explicitly:

```ts
export interface LearnerProfile {
  learner_id: string;
  avoidance_history: AvoidanceEvent[];
  weak_concepts: Record<string, number>;
  streak_count: number;
  last_completed_at: string | null;
  current_task: string | null;
}

export interface CheckInResult {
  type:
    | "overwhelm"
    | "task_aversion"
    | "low_confidence"
    | "perfectionism"
    | "distraction";
  confidence: number;
  one_sentence_reason: string;
}

export interface MicroStepResult {
  micro_step: string;
  nudge_text: string;
}

export interface DiagnosticResult {
  question: string;
  concept_tested: string;
  correct_answer: string;
}

export interface PhotoGradeResult {
  transcription: string;
  extracted_answer: string;
  correct: boolean;
  error_line: string;
  explanation: string;
  weak_concepts: Record<string, number>;
}
```

Parse responses with Zod before updating UI state. A successful HTTP status with
an invalid body is an error, not a partial success.

### Data rules

- Profile query: refetch after `/checkin`, `/complete`, and `/answer-photo`.
- Do not cache photo submissions.
- Do not optimistically invent model output.
- Optimistically mark the local micro-step complete, then reconcile the streak.
- Use `AbortController` for check-in and photo requests.
- Preserve the learner's typed check-in if a request fails.

---

## 14. Migration and deployment

### Phase 1 — scaffold without touching production

Create `frontend/`, install the selected dependencies, define fonts/tokens, and
build the static shell with mocked typed data. Flask remains live on 8090.

### Phase 2 — connect one vertical slice

Connect:

`GET /api/profile → POST /api/checkin → GET /api/next-step`

Do not begin photo UI until this slice works on phone and desktop.

### Phase 3 — connect diagnostic and camera

Connect `/api/diagnostic` and `/api/answer-photo`. Test:

- phone camera capture;
- photo-library selection;
- upload larger than 10MB;
- request lasting 30 seconds;
- retry without losing the selected question.

### Phase 4 — run Next on loopback

- production build;
- systemd service on `127.0.0.1:3000`;
- keep Flask service on `127.0.0.1:8090`;
- verify `http://127.0.0.1:3000/api/health`;
- do not expose either port through UFW.

### Phase 5 — atomic NPM cutover

Change only the study proxy upstream:

`127.0.0.1:8090 → 127.0.0.1:3000`

Keep the current Flask template for rollback. If the Next build fails, point NPM
back to 8090; no DNS or certificate change is required.

---

## 15. Definition of done

### Visual

- [ ] Reads as a living study folio, not a SaaS dashboard or chatbot
- [ ] Editorial split is intentional on desktop and fully adapted on mobile
- [ ] Display and body fonts use the approved pairing
- [ ] Palette uses the defined OKLCH tokens
- [ ] Major folio/photo surfaces use the double-bezel treatment
- [ ] No neon gradients, gradient text, thick side stripes, generic gray
      borders, harsh shadows, or repeated metric cards
- [ ] Icons are light-stroke and purposeful

### Interaction

- [ ] Only one dominant action appears per stage
- [ ] Future stages are progressively disclosed
- [ ] Model waits state a realistic expected duration
- [ ] Photo capture works from camera and library
- [ ] Profile changes are visible after grading
- [ ] Errors preserve learner input and offer a clear retry

### Accessibility

- [ ] Keyboard-only flow completes every stage
- [ ] Focus moves to new stage headings
- [ ] Status and profile updates are announced
- [ ] All targets meet 44×44px minimum
- [ ] Reduced motion is supported
- [ ] Contrast meets WCAG AA

### Engineering

- [ ] TypeScript contains no `any`
- [ ] Every Flask response is typed and runtime-validated
- [ ] Browser requests use same-origin `/api/*`
- [ ] No secrets or VPS addresses ship to the client
- [ ] Next and Flask remain separate loopback services
- [ ] NPM cutover and rollback have both been rehearsed
- [ ] Production build, lint, and phone smoke test pass

---

## 16. Implementation references

- [Next.js self-hosting](https://nextjs.org/docs/app/guides/self-hosting)
- [Next.js rewrites](https://nextjs.org/docs/app/api-reference/config/next-config-js/rewrites)
- [Next.js font optimisation](https://nextjs.org/docs/app/getting-started/fonts)
- [Next.js backend-for-frontend guide](https://nextjs.org/docs/app/guides/backend-for-frontend)
- [`Literata` font source and licence](https://github.com/googlefonts/literata)
- [`Atkinson Hyperlegible` design rationale](https://github.com/googlefonts/atkinson-hyperlegible)
