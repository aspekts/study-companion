"use client";

import { ArrowLeft, ArrowUpRight, Check } from "@phosphor-icons/react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMemo, useState } from "react";

import { BrandMark } from "@/components/brand-mark";
import { FolioShell } from "@/components/folio-shell";
import {
  BLOCKER_OPTIONS,
  saveLearnerContext,
  type AvoidanceType,
  type LearnerContext,
} from "@/lib/learner-context";

type OnboardingStep = 1 | 2 | 3;

const STEP_TITLES: Record<OnboardingStep, string> = {
  1: "Give today’s work a name.",
  2: "What usually happens at the start?",
  3: "Here is how the first session will adapt.",
};

export const OnboardingFlow = () => {
  const router = useRouter();
  const reduceMotion = useReducedMotion();
  const [step, setStep] = useState<OnboardingStep>(1);
  const [name, setName] = useState("");
  const [task, setTask] = useState("Statistics homework");
  const [blocker, setBlocker] = useState<AvoidanceType>("task_aversion");

  const selectedBlocker = useMemo(
    () => BLOCKER_OPTIONS.find((option) => option.id === blocker) ?? BLOCKER_OPTIONS[1],
    [blocker],
  );

  const goBack = (): void => {
    if (step === 1) {
      router.push("/");
      return;
    }
    setStep((current: OnboardingStep) => (current - 1) as OnboardingStep);
  };

  const goForward = (): void => {
    if (step < 3) {
      setStep((current: OnboardingStep) => (current + 1) as OnboardingStep);
    }
  };

  const beginSession = (): void => {
    const context: LearnerContext = {
      name: name.trim(),
      task: task.trim(),
      blocker,
      blockerLabel: selectedBlocker.label,
      checkInSeed: selectedBlocker.checkInSeed,
    };
    saveLearnerContext(context);
    router.push("/study");
  };

  const canContinue = task.trim().length > 2;

  return (
    <main className="onboarding-page">
      <header className="onboarding-header">
        <BrandMark />
        <Link className="quiet-link" href="/study">
          Use returning profile
        </Link>
      </header>

      <div className="onboarding-grid">
        <aside className="onboarding-context">
          <p className="eyebrow">A short introduction</p>
          <h1>Personalisation should begin with listening.</h1>
          <p>
            Two useful details shape the first move. Everything else is learned
            from the work you actually do.
          </p>
          <div className="onboarding-promise">
            <span>What this changes</span>
            <p>
              The size and language of your first action, then the concept
              selected for your paper check.
            </p>
          </div>
        </aside>

        <section className="onboarding-workspace" aria-labelledby="onboarding-title">
          <div className="step-progress" aria-label={`Step ${step} of 3`}>
            <span>0{step}</span>
            <div>
              <span style={{ transform: `scaleX(${step / 3})` }} />
            </div>
            <span>03</span>
          </div>

          <FolioShell>
            <div className="onboarding-folio">
              <button className="back-action" type="button" onClick={goBack}>
                <ArrowLeft aria-hidden="true" size={18} weight="light" />
                Back
              </button>

              <AnimatePresence mode="wait">
                <motion.div
                  key={step}
                  initial={reduceMotion ? false : { opacity: 0, x: 28 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={reduceMotion ? undefined : { opacity: 0, x: -20 }}
                  transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
                >
                  <p className="micro-label">Step {step} of 3</p>
                  <h2 id="onboarding-title">{STEP_TITLES[step]}</h2>

                  {step === 1 && (
                    <div className="onboarding-fields">
                      <label>
                        <span>Your name <small>optional</small></span>
                        <input
                          autoComplete="given-name"
                          value={name}
                          onChange={(event) => setName(event.target.value)}
                          placeholder="What should I call you?"
                        />
                      </label>
                      <label>
                        <span>What are you working on?</span>
                        <input
                          autoFocus
                          value={task}
                          onChange={(event) => setTask(event.target.value)}
                          placeholder="For example, the fractions and percentages worksheet"
                          maxLength={160}
                        />
                      </label>
                      <p className="field-note">
                        Specific is useful: “questions 1–5” gives a better first
                        move than “maths”.
                      </p>
                    </div>
                  )}

                  {step === 2 && (
                    <fieldset className="blocker-options">
                      <legend className="sr-only">
                        Choose what usually gets in the way
                      </legend>
                      {BLOCKER_OPTIONS.map((option) => {
                        const selected = option.id === blocker;
                        return (
                          <label
                            className={selected ? "blocker-option selected" : "blocker-option"}
                            key={option.id}
                          >
                            <input
                              type="radio"
                              name="blocker"
                              value={option.id}
                              checked={selected}
                              onChange={() => setBlocker(option.id)}
                            />
                            <span className="option-marker">
                              {selected && <Check size={14} weight="bold" />}
                            </span>
                            <span>
                              <strong>{option.label}</strong>
                              <small>{option.description}</small>
                            </span>
                          </label>
                        );
                      })}
                    </fieldset>
                  )}

                  {step === 3 && (
                    <div className="onboarding-summary">
                      <div className="summary-line">
                        <span>Today’s work</span>
                        <strong>{task.trim()}</strong>
                      </div>
                      <div className="summary-line">
                        <span>Starting pattern</span>
                        <strong>{selectedBlocker.label}</strong>
                      </div>
                      <div className="summary-intervention">
                        <p className="micro-label">The first session will</p>
                        <p>
                          ask for a short check-in, size one move around{" "}
                          <strong>{selectedBlocker.label.toLowerCase()}</strong>,
                          then select a paper question from the weakest concept
                          in the returning profile.
                        </p>
                      </div>
                      <p className="privacy-note">
                        No account is required for this demo. These two answers
                        stay in this browser; study evidence is stored in the
                        private learner profile.
                      </p>
                    </div>
                  )}
                </motion.div>
              </AnimatePresence>

              <div className="onboarding-actions">
                {step < 3 ? (
                  <button
                    className="primary-action"
                    type="button"
                    disabled={!canContinue}
                    onClick={goForward}
                  >
                    Continue
                    <span className="button-island" aria-hidden="true">
                      <ArrowUpRight size={17} weight="light" />
                    </span>
                  </button>
                ) : (
                  <button
                    className="primary-action"
                    type="button"
                    onClick={beginSession}
                  >
                    Begin my session
                    <span className="button-island" aria-hidden="true">
                      <ArrowUpRight size={17} weight="light" />
                    </span>
                  </button>
                )}
              </div>
            </div>
          </FolioShell>
        </section>
      </div>
    </main>
  );
};
