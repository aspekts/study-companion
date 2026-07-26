import type { Metadata } from "next";
import Link from "next/link";

import { FolioShell } from "@/components/folio-shell";
import { Reveal } from "@/components/reveal";
import { SiteHeader } from "@/components/site-header";

export const metadata: Metadata = {
  title: "Start smaller",
  description:
    "A study companion that adapts the next move to why you are stuck, then remembers what needs practice.",
};

const FLOW = [
  {
    number: "01",
    title: "Say what is getting in the way.",
    body: "A short, honest check-in gives Gemma the emotional context behind the delay—not just the task name.",
    annotation: "Hard to begin",
  },
  {
    number: "02",
    title: "Receive one move small enough to start.",
    body: "The intervention changes with the pattern: overwhelm needs boundaries; low confidence needs evidence.",
    annotation: "Under two minutes",
  },
  {
    number: "03",
    title: "Work one weak spot on paper.",
    body: "A verified question is selected from the learner’s lowest-confidence concept, never chosen at random.",
    annotation: "Fractions · 30%",
  },
  {
    number: "04",
    title: "Photograph the working. Update the memory.",
    body: "Gemma reads the page; deterministic grading checks the answer; the profile changes with the evidence.",
    annotation: "30% → 50%",
  },
] as const;

export default function HomePage() {
  return (
    <main>
      <SiteHeader />

      <section className="hero-section">
        <div className="hero-grid page-shell">
          <div className="hero-copy">
            <Reveal>
              <p className="eyebrow">A study companion that remembers</p>
            </Reveal>
            <Reveal delay={0.06}>
              <h1>
                Start smaller.
                <span>Learn what keeps getting in the way.</span>
              </h1>
            </Reveal>
            <Reveal delay={0.12}>
              <p className="hero-intro">
                Study Companion turns the reason you are avoiding the work into
                one achievable move—then builds a more useful picture of how
                you learn each time you return.
              </p>
            </Reveal>
            <Reveal className="hero-actions" delay={0.18}>
              <Link className="primary-action" href="/onboarding">
                Shape my first session
                <span className="button-island" aria-hidden="true">
                  ↗
                </span>
              </Link>
              <Link className="text-action" href="/#how-it-works">
                See how it adapts <span aria-hidden="true">↓</span>
              </Link>
            </Reveal>
            <Reveal className="hero-footnote" delay={0.24}>
              <span className="status-dot" aria-hidden="true" />
              Adapted with Gemma 4 · Your work stays on this private demo server
            </Reveal>
          </div>

          <Reveal className="hero-object" delay={0.12}>
            <FolioShell className="memory-preview">
              <div className="preview-topline">
                <span>Session 04</span>
                <span>Returning learner</span>
              </div>
              <div className="preview-statement">
                <p className="micro-label">Today’s first move</p>
                <h2>Open question one. Underline only what it asks you to find.</h2>
              </div>
              <div className="margin-note">
                <span>Pattern noticed</span>
                <strong>Hard to begin</strong>
                <p>Starting—not finishing—has been the friction lately.</p>
              </div>
              <div className="preview-confidence">
                <div>
                  <span>Fraction operations</span>
                  <strong>30%</strong>
                </div>
                <div className="preview-track">
                  <span />
                </div>
                <p>Selected for today’s check</p>
              </div>
              <div className="folio-number" aria-hidden="true">
                04
              </div>
            </FolioShell>
            <p className="object-caption">
              One evolving learner profile shapes the nudge and the question.
            </p>
          </Reveal>
        </div>
      </section>

      <section className="thesis-section page-shell" id="memory">
        <Reveal className="thesis-heading">
          <p className="eyebrow">Personal, in a way you can see</p>
          <h2>The same memory holds the emotional and academic picture.</h2>
        </Reveal>
        <Reveal className="thesis-aside" delay={0.08}>
          <p>
            Most study tools know what you typed. Study Companion remembers why
            starting was difficult and which concepts need another look.
          </p>
          <div className="handwritten-note" aria-label="Design principle">
            Not more pressure.
            <br />
            Better-sized work.
          </div>
        </Reveal>
      </section>

      <section className="process-section" id="how-it-works">
        <div className="page-shell">
          <Reveal className="section-heading">
            <p className="eyebrow">One connected loop</p>
            <h2>From avoidance to useful evidence.</h2>
          </Reveal>
          <div className="process-ledger">
            {FLOW.map((item, index: number) => (
              <Reveal
                className="process-row"
                delay={index * 0.05}
                key={item.number}
              >
                <span className="process-number">{item.number}</span>
                <h3>{item.title}</h3>
                <p>{item.body}</p>
                <span className="process-annotation">{item.annotation}</span>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      <section className="evidence-section page-shell">
        <Reveal className="evidence-copy">
          <p className="eyebrow">Handwriting becomes evidence</p>
          <h2>The page matters more than the chat.</h2>
          <p>
            Work the question naturally. Photograph every line. Gemma
            transcribes what is actually there, while verified Python grading
            decides whether the answer holds together.
          </p>
          <ul className="quiet-list">
            <li>No invented reasoning theatre</li>
            <li>No penalty when a photograph cannot be read</li>
            <li>A visible confidence update after every graded check</li>
          </ul>
        </Reveal>

        <Reveal className="evidence-object" delay={0.1}>
          <div className="paper-stack" aria-label="Example handwritten review">
            <div className="paper-sheet paper-sheet-back" />
            <div className="paper-sheet paper-sheet-front">
              <span className="paper-label">Linear equations · check 03</span>
              <p>5x − 4 = 2x + 11</p>
              <p>3x − 4 = 11</p>
              <p>3x = 15</p>
              <p className="paper-answer">x = 5</p>
              <div className="pencil-mark">
                <span>holds together</span>
                <span aria-hidden="true">✓</span>
              </div>
            </div>
          </div>
        </Reveal>
      </section>

      <section className="closing-section">
        <Reveal className="closing-inner page-shell">
          <p className="eyebrow">Begin with two honest answers</p>
          <h2>What are you working on—and what usually gets in the way?</h2>
          <p>
            That is enough context to make the first move personal. The rest of
            the profile earns its detail over time.
          </p>
          <Link className="primary-action light-action" href="/onboarding">
            Shape my first session
            <span className="button-island" aria-hidden="true">
              ↗
            </span>
          </Link>
        </Reveal>
      </section>

      <footer className="site-footer page-shell">
        <p>Study Companion · GDG Aberdeen</p>
        <p>Built with Gemma 4, Flask, and Next.js</p>
      </footer>
    </main>
  );
}
