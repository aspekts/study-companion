import type { Metadata } from "next";
import Link from "next/link";

import { AnchorLink } from "@/components/anchor-link";
import { FolioShell } from "@/components/folio-shell";
import { ArrowDown, ArrowUpRight } from "@/components/glyph";
import { Reveal } from "@/components/reveal";
import { SiteHeader } from "@/components/site-header";

export const metadata: Metadata = {
  title: "National 5 Maths — start smaller",
  description:
    "A National 5 Maths companion that turns the reason you are putting the work off into one move under two minutes, then remembers which topics need another look.",
};

// Confidence figures match how the app actually behaves: a concept sits at 45%,
// and a correct answer moves it by 0.2 to 65%. Kept honest so the landing page
// and the running demo cannot drift apart.
const FLOW = [
  {
    number: "01",
    title: "Say what is getting in the way.",
    body: "Two sentences is enough. Gemma works out whether it is feeling overwhelmed, not believing you can do it, or just not wanting to start.",
    annotation: "About 30 seconds",
  },
  {
    number: "02",
    title: "Get one move small enough to actually start.",
    body: "The step changes with the reason. Overwhelmed gets a boundary — cover the page, do one question. Low confidence gets proof you can already do part of it.",
    annotation: "Under two minutes",
  },
  {
    number: "03",
    title: "Do one question on paper.",
    body: "You get a real National 5 question from whichever topic you are weakest at. Every question and answer was checked by a person, not made up by the model.",
    annotation: "Fractions · 45%",
  },
  {
    number: "04",
    title: "Photograph your working.",
    body: "Gemma reads your handwriting and points at the first line that goes wrong — not just a cross at the bottom. Your topic score moves with what it found.",
    annotation: "45% → 65%",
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
              <p className="eyebrow">National 5 Maths · SQA course topics</p>
            </Reveal>
            <Reveal delay={0.06}>
              <h1>
                Start smaller.
                <span>Get through National 5 Maths one move at a time.</span>
              </h1>
            </Reveal>
            <Reveal delay={0.12}>
              <p className="hero-intro">
                Tell it what you are meant to be doing and what is stopping you.
                You get one thing to do that takes under two minutes — then it
                remembers which National 5 topics you need to come back to.
              </p>
            </Reveal>
            <Reveal className="hero-actions" delay={0.18}>
              <Link className="primary-action" href="/onboarding">
                Start my first session
                <span className="button-island" aria-hidden="true">
                  <ArrowUpRight />
                </span>
              </Link>
              <AnchorLink className="text-action" href="/#how-it-works">
                See how it works <ArrowDown />
              </AnchorLink>
            </Reveal>
            <Reveal className="hero-footnote" delay={0.24}>
              <span className="status-dot" aria-hidden="true" />
              Runs on Gemma 4, on our own server · Your work and your photos never leave it
            </Reveal>
          </div>

          <Reveal className="hero-object" delay={0.12}>
            <FolioShell className="memory-preview">
              <div className="preview-topline">
                <span>Example learner</span>
                <span>Day 4</span>
              </div>
              <div className="preview-statement">
                <p className="micro-label">The move it gave them today</p>
                <h2>Open question one. Underline only what it asks you to find.</h2>
              </div>
              <div className="margin-note">
                <span>What it noticed about them</span>
                <strong>Starting is the hard part</strong>
                <p>
                  They finish work once they begin. It is the beginning that
                  keeps not happening.
                </p>
              </div>
              <div className="preview-confidence">
                <div>
                  <span>Fractions</span>
                  <strong>45%</strong>
                </div>
                <div className="preview-track">
                  <span />
                </div>
                <p>Their weakest topic — so today’s question comes from it</p>
              </div>
              <div className="folio-number" aria-hidden="true">
                04
              </div>
            </FolioShell>
            <p className="object-caption">
              This is the profile the app keeps for one learner. It decides both
              the nudge they get and the question they are asked.
            </p>
          </Reveal>
        </div>
      </section>

      <section className="thesis-section page-shell" id="memory">
        <Reveal className="thesis-heading">
          <p className="eyebrow">It remembers you, not just your answers</p>
          <h2>One memory for how the work is going, and why it has not started.</h2>
        </Reveal>
        <Reveal className="thesis-aside" delay={0.08}>
          <p>
            Most study apps only know what you typed into them. This one
            remembers why starting was hard on Tuesday, and which National 5
            topics still need another look.
          </p>
          <div className="handwritten-note" aria-label="Design principle">
            Not more pressure.
            <br />
            A smaller first step.
          </div>
        </Reveal>
      </section>

      <section className="process-section" id="how-it-works">
        <div className="page-shell">
          <Reveal className="section-heading">
            <p className="eyebrow">How it works</p>
            <h2>Four steps, start to finish.</h2>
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
          <p className="eyebrow">Your handwriting is the evidence</p>
          <h2>What you wrote on paper matters more than what you type.</h2>
          <p>
            Work the question the way you normally would. Photograph every line.
            Gemma reads what is actually on the page, and separate checked code
            decides whether the answer is right.
          </p>
          <ul className="quiet-list">
            <li>It never invents working you did not write</li>
            <li>A photo it cannot read changes nothing on your profile</li>
            <li>You see your topic score move after every check</li>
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
                <span>every line follows</span>
              </div>
            </div>
          </div>
        </Reveal>
      </section>

      <section className="closing-section">
        <Reveal className="closing-inner page-shell">
          <p className="eyebrow">Begin with just two honest answers</p>
          <h2>What are you working on—and what usually gets in the way?</h2>
          <p>
            That is all it needs to make the first move yours. Everything else it
            learns as you go.
          </p>
          <Link className="primary-action light-action" href="/onboarding">
            Start my first session
            <span className="button-island" aria-hidden="true">
              <ArrowUpRight />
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
