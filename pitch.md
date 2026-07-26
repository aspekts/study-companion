# Study Companion — powered by Gemma 4, running locally

## One-liner

Study Companion reads *why* you're stuck, not just *what* you typed: a locally-run Gemma 4 model classifies your specific avoidance type, hands you a micro-step sized to that exact blocker, then reads a photo of your handwritten maths to find the first line where you went wrong — all writing back to one per-learner profile that gets smarter every session.

## Problem

Generic study bots respond to the words you type, not the reason you're avoiding the work. "I don't want to start my algebra homework" gets the same canned "You've got this! Break it into small steps!" whether you're overwhelmed, bored, scared of getting it wrong, or a perfectionist who won't start until conditions are perfect — and those blockers need opposite interventions. They also have no idea what you're actually weak at: they mark answers right or wrong but never build a picture of *where* your understanding breaks down. The result is encouragement that doesn't land and practice that isn't targeted. Learners bounce off both, and procrastination wins.

## Our approach — the insight

There is exactly **one data structure** at the heart of Study Companion: a per-learner profile that Gemma 4 both **reads from** and **writes to** on every single interaction. That profile holds the emotional signal (which avoidance types recur for this person) and the cognitive signal (a running weak-concept score across algebra concepts).

Here is the thesis: the hackathon's two tracks are not two problems. "Adaptive interventions for the emotional side of procrastination" (Motivation & Habits) and "identifying weak spots and building a picture over time" (Personalisation) are **the same profile viewed from two angles**. Every nudge is conditioned on the emotional side of the profile; every diagnostic question is conditioned on the cognitive side; every photo of handwritten working updates it. Nothing is templated — the micro-step you get and the question you're served are both generated live against *your* stored state. Win one track well and you have already won the other, because they share state.

## 3-minute live demo script

**[0:00–0:20] Open on a seeded returning user.** Load the app already logged in as "Maya," a profile with 5 days of history. Point at the screen: a **streak counter showing 5 days**, and a **weak-concept panel** where "solving linear equations" sits at 0.7 (high weakness) and "expanding brackets" at 0.2. Say: *"This is a returning learner. Notice the app already knows her — this is her profile, and everything you're about to see is conditioned on it."*

**[0:20–0:55] Honest check-in.** Type a real, messy check-in: *"I have three assignments due and I genuinely don't know where to start, my brain just shuts down."* Hit submit. On screen, Gemma 4 returns — via **native schema-constrained structured output**, not scraped JSON — a classification badge: **`overwhelm`**. Say: *"It didn't just detect a negative mood. It classified the *type* of avoidance — overwhelm, not task-aversion, not low-confidence."* The nudge appears, sized to overwhelm: *"You don't need a plan for all three. Pick the one due soonest and do only the first 5 minutes — just open it and write the question at the top."* Say: *"A perfectionist would have gotten the opposite advice. The intervention is matched to the blocker."*

**[0:55–1:30] Targeted diagnostic question.** Click "Ready to try one." The app generates a question live — *"Solve for x: 3x + 7 = 22"* — and calls out on screen: **"Targeting: solving linear equations (your weakest concept)."** Say: *"It didn't pick a random question. It read her profile, saw linear equations at 0.7, and generated a question aimed straight at the weak spot."*

**[1:30–2:20] Photograph the handwritten answer.** Hold up a pre-written sheet of paper with **deliberately wrong** working:
```
3x + 7 = 22
3x = 22 + 7
3x = 29
x = 9.67
```
Snap the photo in-app. Gemma 4's **native multimodal vision** reads the handwriting — no OCR bolt-on. On screen: *"I read your working. Line 2: you added 7 to both sides instead of subtracting. It should be 3x = 22 − 7 = 15, so x = 5. This is the same subtraction-across-equals slip we've seen before."* Say: *"It didn't just mark it wrong. It found the **first line** the error occurred and named the misconception."*

**[2:20–2:50] The profile shifts, live.** Cut back to the weak-concept panel: **"solving linear equations" animates from 0.7 → 0.78** as the error is written back. Say: *"That's the whole product in one frame. The photo just updated her profile. Next session's questions and next session's nudges will both be conditioned on this new number."*

**[2:50–3:00] Close on the picture over time.** Point at the trend sparkline in the panel. Say: *"Five days ago this was one number. Now it's a picture — and it's the **same picture** that decides how we motivate her and what we teach her. One profile, both tracks."*

**Closing line:** *"Study Companion doesn't guess at generic encouragement — it runs a local, private Gemma 4 that learns one learner deeply enough to fight their procrastination and fix their maths from the same page."*

## Rubric mapping

| Track | Rubric line | Feature that hits it |
|---|---|---|
| Motivation & Habits | Streaks / accountability | Persistent streak counter tied to daily check-ins, stored in the profile |
| Motivation & Habits | Adaptive pacing | Micro-step size is generated to match the classified avoidance type (a 5-minute open vs a full plan) |
| Motivation & Habits | Emotional-side interventions | Gemma 4 classifies avoidance type (overwhelm / task_aversion / low_confidence / perfectionism / distraction) and generates the matched nudge — not generic praise |
| Personalisation | Individual adaptation | Every question and nudge is conditioned on this learner's stored profile; nothing templated |
| Personalisation | Weak-spot identification | Handwriting reader finds the first error line and names the misconception, updating the concept score |
| Personalisation | Picture over time | Weak-concept scores accumulate across sessions and render as a trend the learner can see |
| Overall (both) | Multimodal use | Gemma 4 native vision reads photos of handwritten working directly — the bridge that writes cognitive data into the shared profile |
| Overall (both) | Shared IP | One profile that Gemma reads from and writes to satisfies both tracks because they are the same state viewed two ways |

## "Isn't this just a wrapper?"

No — a wrapper forwards your text to a model and returns the reply. Our IP is the **classification → profile → generation feedback loop**: Gemma classifies the blocker and the error, those results are written to a persistent per-learner profile, and every subsequent generation is *conditioned on that profile as shared state*. That loop is the product; the model call is one step inside it. And it is only possible because of what this specific release gives us: **native function-calling / schema-constrained structured output** (~86% tool-calling accuracy on Gemma 4 vs ~6.6% on Gemma 3 — reliable classification instead of prompt-and-pray JSON), **native multimodal vision** to read handwriting, and **fully local execution via Ollama** so we can build a longitudinal profile of a real learner without a single byte of their data leaving the box.

## Anticipated judge Q&A

**Q: How accurate is the avoidance classification and the error-finding? What if it gets the type wrong?**
A: Classification runs through Gemma 4's schema-constrained structured output, which locks the answer to one of five defined types — that's the ~86% tool-calling accuracy the release ships with, not free-text guessing. If a nudge misses, the learner can re-check-in in one tap and the mis-classification isn't written as a hard fact; it's a weighted signal that self-corrects as the profile accumulates. For error-finding, we return the specific line and misconception so the learner can immediately see whether it's right, rather than a black-box verdict.

**Q: Cold start — a brand-new learner has no profile. Doesn't the whole thesis fall apart on day one?**
A: Day one is a warm-up, not a wall. The first check-in still gets a correctly classified, matched nudge (the emotional side needs no history), and the first few questions probe across concepts to seed the weak-concept scores fast. The demo opens on a seeded returning user precisely because that's the state the product is optimised for — but the seeding is just real sessions we ran ahead of time, not fake data.

**Q: What's real versus seeded in the demo?**
A: The classification, question generation, handwriting reading, and profile writes are all live against a real local Gemma 4. What's "seeded" is only Maya's five days of prior history — genuine sessions we ran in advance so you can see the personalisation immediately instead of watching us build a profile from scratch on stage.

**Q: This only does algebra. How does it scale to other subjects?**
A: The architecture is subject-agnostic — the profile stores concept-keyed weakness scores, and question generation plus error-reading are prompted per concept. Algebra is the demo domain because handwritten working makes the multimodal payoff visible; extending to, say, calculus or chemistry equations is new concept definitions and prompts, not a new architecture. The feedback loop is the reusable part.

**Q: Privacy — you're handling photos of a student's work and their emotional state. Where does that go?**
A: Nowhere. Gemma 4 runs locally via Ollama on our own box; the photo, the check-in text, and the profile never leave it. That's not a compliance checkbox — it's what makes the product ethically viable, because a learner's procrastination triggers and their weakest subjects are exactly the data you don't want on a third-party API.

**Q: Why does one profile serving both tracks make you the overall winner rather than just good at one?**
A: Because the two tracks reward the same underlying capability from two directions, and we built the capability once. The emotional interventions and the cognitive personalisation aren't two features bolted together — they read and write the same state, so improving either one compounds the other. A submission that treats them as separate is doing twice the work for a weaker result.
