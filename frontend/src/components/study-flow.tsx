"use client";

import {
  ArrowCounterClockwise,
  ArrowLeft,
  ArrowUpRight,
  Camera,
  Check,
  FileImage,
  PencilSimpleLine,
} from "@phosphor-icons/react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import Image from "next/image";
import Link from "next/link";
import { useEffect, useMemo, useRef, useState } from "react";

import { BrandMark } from "@/components/brand-mark";
import { FolioShell } from "@/components/folio-shell";
import { MemoryRail } from "@/components/memory-rail";
import {
  apiRequest,
  CheckInSchema,
  CompleteSchema,
  DecisionSchema,
  DiagnosticSchema,
  errorMessage,
  MicroStepSchema,
  PhotoResultSchema,
  ProfileSchema,
  ReflectionSchema,
  TopicRouteSchema,
  type CheckInResult,
  type Decision,
  type DiagnosticResult,
  type LearnerProfile,
  type MicroStepResult,
  type PhotoResult,
  type Progress,
  type Reflection,
  type TopicRoute,
} from "@/lib/api";
import { AVOIDANCE_LABELS, formatPercent, humaniseConcept } from "@/lib/labels";
import { readLearnerContext, type LearnerContext } from "@/lib/learner-context";

type StudyStage =
  | "check-in"
  | "micro-step"
  | "diagnostic"
  | "photo"
  | "review"
  | "complete";

const STAGE_ORDER: ReadonlyArray<StudyStage> = [
  "check-in",
  "micro-step",
  "diagnostic",
  "photo",
  "review",
  "complete",
];

const STAGE_LABELS: Record<StudyStage, string> = {
  "check-in": "Check-in",
  "micro-step": "First move",
  diagnostic: "Paper check",
  photo: "Photograph",
  review: "Review",
  complete: "Reflection",
};

// The raw tool name is deliberately shown alongside the plain-English one: that
// Gemma chose the action itself is the claim this screen is making, so it should
// be legible rather than paraphrased away.
const TOOL_LABELS: Record<Decision["tool"], string> = {
  serve_practice_question: "serve a verified practice question",
  give_micro_step: "make the first step smaller",
  show_progress: "show what has improved",
};

// Review found "your topic is Applications" meaningless to a National 5 student
// -- the SQA area names are how the course is filed, not how anyone talks about
// it. Showing what the area looks like in the exam paper makes the link concrete.
const AREA_EXAM_EXAMPLES: Record<string, string> = {
  applications:
    "In the exam, this area reads like: “A jacket costing £240 is reduced by 15% in a sale. Work out the sale price.” Fractions, percentages and statistics all sit here.",
  relationships:
    "In the exam, this area reads like: “A straight line passes through (2, 5) and (6, 13). Find the equation of the line.” Equations, graphs and trigonometry sit here.",
  expressions_and_formulae:
    "In the exam, this area reads like: “Expand and simplify (x + 3)(x − 5).” Surds, indices, brackets and factorising sit here.",
};

interface PendingState {
  label: string;
  startedAt: number;
}

export const StudyFlow = () => {
  const reduceMotion = useReducedMotion();
  const cameraInputRef = useRef<HTMLInputElement>(null);
  const libraryInputRef = useRef<HTMLInputElement>(null);
  const workspaceRef = useRef<HTMLElement>(null);
  const [learnerContext, setLearnerContext] = useState<LearnerContext | null>(null);
  const [profile, setProfile] = useState<LearnerProfile | null>(null);
  const [profileLoading, setProfileLoading] = useState(true);
  const [stage, setStage] = useState<StudyStage>("check-in");
  const [task, setTask] = useState("");
  const [checkInText, setCheckInText] = useState("");
  const [classification, setClassification] = useState<CheckInResult | null>(null);
  const [topicRoute, setTopicRoute] = useState<TopicRoute | null>(null);
  const [microStep, setMicroStep] = useState<MicroStepResult | null>(null);
  const [diagnostic, setDiagnostic] = useState<DiagnosticResult | null>(null);
  const [photoResult, setPhotoResult] = useState<PhotoResult | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [askText, setAskText] = useState("");
  const [decision, setDecision] = useState<Decision | null>(null);
  const [progressPanel, setProgressPanel] = useState<Progress | null>(null);
  const [reflection, setReflection] = useState<Reflection | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [pending, setPending] = useState<PendingState | null>(null);
  const [elapsed, setElapsed] = useState(0);
  const [changedConcept, setChangedConcept] = useState<string | undefined>();
  const [previousConfidence, setPreviousConfidence] = useState<number | undefined>();

  const loadProfile = async (): Promise<LearnerProfile> => {
    const nextProfile = await apiRequest("/profile", ProfileSchema, {
      cache: "no-store",
    });
    setProfile(nextProfile);
    return nextProfile;
  };

  useEffect(() => {
    void Promise.resolve(readLearnerContext())
      .then(async (context: LearnerContext | null) => {
        const nextProfile = await loadProfile();
        return { context, nextProfile };
      })
      .then(({ context, nextProfile }) => {
        setLearnerContext(context);
        setTask(context?.task || nextProfile.current_task || "");
        setCheckInText(context?.checkInSeed || "");
      })
      .catch((error: unknown) => setNotice(errorMessage(error)))
      .finally(() => setProfileLoading(false));
  }, []);

  useEffect(() => {
    if (!pending) return;
    const updateElapsed = (): void => {
      setElapsed(Math.floor((Date.now() - pending.startedAt) / 1000));
    };
    const timer = window.setInterval(updateElapsed, 1000);
    return () => window.clearInterval(timer);
  }, [pending]);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  useEffect(() => {
    if (stage === "check-in" || window.innerWidth >= 768) return;
    workspaceRef.current?.scrollIntoView({
      behavior: reduceMotion ? "auto" : "smooth",
      block: "start",
    });
  }, [reduceMotion, stage]);

  const stageIndex = STAGE_ORDER.indexOf(stage);
  const completedStages = STAGE_ORDER.slice(0, stageIndex);
  const weakestConcept = useMemo(() => {
    if (!profile) return null;
    return Object.entries(profile.weak_concepts).sort(
      ([, first], [, second]) => first - second,
    )[0];
  }, [profile]);

  // Display names come from the question bank, so the rail reads "Spread and
  // quartiles" rather than a de-underscored key.
  const conceptLabels = useMemo(() => {
    const labels: Record<string, string> = {};
    for (const entry of topicRoute?.concepts ?? []) {
      labels[entry.concept] = entry.display;
    }
    return labels;
  }, [topicRoute]);

  const beginPending = (label: string): void => {
    setNotice(null);
    setElapsed(0);
    setPending({ label, startedAt: Date.now() });
  };

  const finishPending = (): void => setPending(null);

  const submitCheckIn = async (): Promise<void> => {
    if (!task.trim() || !checkInText.trim()) {
      setNotice("Name the task and add a short, honest check-in first.");
      return;
    }

    const trimmedTask = task.trim();
    // Route the topic before anything else: the check-in and the first move are
    // both conditioned on it, and the diagnostic afterwards draws only from the
    // verified concepts this returns. Skipped when the task has not changed, so
    // a second check-in on the same work does not pay for the same routing.
    const alreadyRouted =
      Boolean(profile?.topic_area) && trimmedTask === profile?.current_task;

    beginPending(
      alreadyRouted
        ? "Gemma is reading the pattern — usually 9–14 seconds"
        : "Gemma is matching your topic to the question bank — usually 12–18 seconds",
    );
    try {
      if (!alreadyRouted) {
        const route = await apiRequest("/topic", TopicRouteSchema, {
          method: "POST",
          body: JSON.stringify({ raw_text: trimmedTask }),
        });
        setTopicRoute(route);
        setPending({
          label: "Topic matched. Reading the pattern — usually 9–14 seconds",
          startedAt: Date.now(),
        });
      }
      const result = await apiRequest("/checkin", CheckInSchema, {
        method: "POST",
        body: JSON.stringify({
          raw_text: checkInText.trim(),
          current_task: trimmedTask,
        }),
      });
      setClassification(result);
      setPending({
        label: "Pattern found. Sizing one first move — usually 9–14 seconds",
        startedAt: Date.now(),
      });
      const nextMove = await apiRequest("/next-step", MicroStepSchema);
      setMicroStep(nextMove);
      await loadProfile();
      setStage("micro-step");
    } catch (error: unknown) {
      setNotice(errorMessage(error));
    } finally {
      finishPending();
    }
  };

  const regenerateMicroStep = async (): Promise<void> => {
    beginPending("Making the first move smaller");
    try {
      setMicroStep(await apiRequest("/next-step", MicroStepSchema));
    } catch (error: unknown) {
      setNotice(errorMessage(error));
    } finally {
      finishPending();
    }
  };

  // Hand the next move to Gemma as a native tool call. The linear path above is
  // untouched: this is an extra door, so a demo can skip it entirely.
  const askGemma = async (): Promise<void> => {
    const text = askText.trim();
    if (!text) {
      setNotice("Say what you would rather do first.");
      return;
    }

    // One model call whichever tool it picks: the question comes from the bank
    // and the smaller step from steps.py, so neither branch generates again.
    beginPending("Gemma is choosing what to do next — usually 13–18 seconds");
    try {
      const result = await apiRequest("/decide", DecisionSchema, {
        method: "POST",
        body: JSON.stringify({ raw_text: text }),
        timeoutMs: 150_000,
      });
      setDecision(result);
      setProgressPanel(null);
      setAskText("");

      if (result.question) {
        setDiagnostic(result.question);
        setStage("diagnostic");
      } else if (result.micro_step) {
        setMicroStep(result.micro_step);
      } else if (result.progress) {
        setProgressPanel(result.progress);
      }
    } catch (error: unknown) {
      setNotice(errorMessage(error));
    } finally {
      finishPending();
    }
  };

  const chooseDiagnostic = async (): Promise<void> => {
    beginPending("Choosing a verified question from your weakest concept");
    try {
      const result = await apiRequest("/diagnostic", DiagnosticSchema, {
        method: "POST",
        body: "{}",
      });
      setDiagnostic(result);
      setStage("diagnostic");
    } catch (error: unknown) {
      setNotice(errorMessage(error));
    } finally {
      finishPending();
    }
  };

  const selectPhoto = (file: File | undefined): void => {
    if (!file) return;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setPhotoResult(null);
    setNotice(null);
  };

  const gradePhoto = async (): Promise<void> => {
    if (!selectedFile || !diagnostic) {
      setNotice("Choose a clear photograph of your working first.");
      return;
    }

    const formData = new FormData();
    formData.append("image", selectedFile);
    formData.append("question", diagnostic.question);
    formData.append("correct_answer", diagnostic.correct_answer);
    formData.append("concept_tested", diagnostic.concept_tested);

    beginPending("Gemma is reading the page — usually about 25 seconds");
    try {
      const result = await apiRequest("/answer-photo", PhotoResultSchema, {
        method: "POST",
        body: formData,
        timeoutMs: 200_000,
      });
      setPhotoResult(result);

      if (result.status === "unreadable") {
        setNotice(result.explanation);
        return;
      }

      const before = profile?.weak_concepts[diagnostic.concept_tested];
      setPreviousConfidence(before);
      setChangedConcept(diagnostic.concept_tested);
      if (profile) {
        setProfile({
          ...profile,
          weak_concepts: result.weak_concepts,
        });
      }
      setStage("review");
    } catch (error: unknown) {
      setNotice(errorMessage(error));
    } finally {
      finishPending();
    }
  };

  const completeSession = async (): Promise<void> => {
    beginPending("Adding this study day to your record");
    try {
      await apiRequest("/complete", CompleteSchema, {
        method: "POST",
        body: "{}",
      });
      await loadProfile();
      setStage("complete");

      // The reflection is the payoff, not a gate. The study day is already
      // recorded by this point, so if reading the pattern back fails the screen
      // falls through to the computed summary instead of losing the completion.
      setPending({
        label: "Gemma is reading your pattern back — usually 18–25 seconds",
        startedAt: Date.now(),
      });
      try {
        setReflection(
          await apiRequest("/reflection", ReflectionSchema, {
            cache: "no-store",
            timeoutMs: 150_000,
          }),
        );
      } catch (error: unknown) {
        setNotice(errorMessage(error));
      }
    } catch (error: unknown) {
      setNotice(errorMessage(error));
    } finally {
      finishPending();
    }
  };

  const resetFrontendSession = (): void => {
    setStage("check-in");
    setClassification(null);
    setMicroStep(null);
    setDiagnostic(null);
    setPhotoResult(null);
    setSelectedFile(null);
    setPreviewUrl(null);
    setChangedConcept(undefined);
    setPreviousConfidence(undefined);
    setAskText("");
    setDecision(null);
    setProgressPanel(null);
    setReflection(null);
    setNotice(null);
  };

  // Rendered on the micro-step scene AND on the diagnostic scene: choosing
  // serve_practice_question jumps straight to the question, and the proof that
  // Gemma made that call itself would otherwise leave the screen with it.
  const decisionNote = decision ? (
    <p className="tool-decision">
      Gemma called <code>{decision.tool}</code>
      {typeof decision.tool_args.concept === "string"
        ? ` with concept "${decision.tool_args.concept}"`
        : ""}{" "}
      — {TOOL_LABELS[decision.tool]}
      {decision.fallback
        ? ". No tool call came back, so this fell through to a question."
        : "."}
    </p>
  ) : null;

  const sceneAnimation = reduceMotion
    ? {}
    : {
        initial: { opacity: 0, y: 24 },
        animate: { opacity: 1, y: 0 },
        exit: { opacity: 0, y: -16 },
        transition: { duration: 0.55, ease: [0.16, 1, 0.3, 1] as const },
      };

  return (
    <main className="study-page">
      <header className="session-header">
        <BrandMark />
        <div className="session-meta">
          <span className="model-ready">
            <span aria-hidden="true" />
            Gemma 4 ready
          </span>
          <button className="reset-action" type="button" onClick={resetFrontendSession}>
            <ArrowCounterClockwise size={16} weight="light" aria-hidden="true" />
            Reset view
          </button>
        </div>
      </header>

      <div className="study-layout">
        <MemoryRail
          profile={profile}
          profileLoading={profileLoading}
          changedConcept={changedConcept}
          previousConfidence={previousConfidence}
          collapseKey={stage}
          conceptLabels={conceptLabels}
          topicLabel={topicRoute?.topic_area_display ?? null}
        />

        <section
          className="study-workspace"
          aria-labelledby="folio-title"
          ref={workspaceRef}
        >
          <div className="session-kicker">
            <div>
              <p className="eyebrow">
                Session {String((profile?.streak_count ?? 3) + 1).padStart(2, "0")} ·
                continuing a saved record
              </p>
              <p>
                {learnerContext?.name
                  ? `A first move for ${learnerContext.name}`
                  : "Today’s study folio"}
              </p>
              {/* Review: "says session 06, I just signed up". The demo opens on a
                  learner who already has history, which is the whole point -- but
                  nothing said so, and the number read like a bug. */}
              <p className="session-provenance">
                You are picking up an existing learner profile with{" "}
                {profile?.streak_count ?? 0} previous study{" "}
                {(profile?.streak_count ?? 0) === 1 ? "day" : "days"} already on
                it, so today is session{" "}
                {String((profile?.streak_count ?? 3) + 1).padStart(2, "0")}.
              </p>
            </div>
            <span>
              0{stageIndex + 1} / 0{STAGE_ORDER.length}
            </span>
          </div>

          {completedStages.length > 0 && (
            <ol className="session-ledger" aria-label="Completed study stages">
              {completedStages.map((completedStage, index: number) => (
                <li key={completedStage}>
                  <span>0{index + 1}</span>
                  <span>{STAGE_LABELS[completedStage]}</span>
                  <Check size={15} weight="bold" aria-label="Complete" />
                </li>
              ))}
            </ol>
          )}

          <FolioShell className="active-study-folio">
            <div className="study-scene">
              <AnimatePresence mode="wait">
                <motion.div key={stage} {...sceneAnimation}>
                  {stage === "check-in" && (
                    <div className="scene-content">
                      <p className="micro-label">Check-in</p>
                      <h1 id="folio-title">Let’s make starting smaller.</h1>
                      <p className="scene-intro">
                        Say what the work is and what is happening around it.
                        Honesty is more useful than motivation here.
                      </p>
                      <div className="checkin-fields">
                        <label>
                          <span>What are you working on?</span>
                          <input
                            value={task}
                            onChange={(event) => setTask(event.target.value)}
                            maxLength={160}
                          />
                        </label>
                        <label>
                          <span>What is getting in the way right now?</span>
                          <textarea
                            value={checkInText}
                            onChange={(event) => setCheckInText(event.target.value)}
                            maxLength={1000}
                            placeholder="There are five topics I don’t get and mocks are in two weeks — I don’t even know where to start."
                          />
                        </label>
                      </div>
                      {learnerContext && (
                        <p className="memory-cue">
                          You chose <strong>{learnerContext.blockerLabel.toLowerCase()}</strong>{" "}
                          as a familiar starting pattern. Change the words above
                          if today feels different.
                        </p>
                      )}
                      <button
                        className="primary-action"
                        type="button"
                        disabled={pending !== null}
                        onClick={() => void submitCheckIn()}
                      >
                        Find my first move
                        <span className="button-island" aria-hidden="true">
                          <ArrowUpRight size={18} weight="light" />
                        </span>
                      </button>
                    </div>
                  )}

                  {stage === "micro-step" && classification && microStep && (
                    <div className="scene-content">
                      <p className="micro-label">Pattern noticed</p>
                      <div className="classification-note">
                        <span>{AVOIDANCE_LABELS[classification.type]}</span>
                        <span>{Math.round(classification.confidence * 100)}% signal</span>
                      </div>
                      <p className="classification-reason">
                        {classification.one_sentence_reason}
                      </p>
                      {topicRoute?.topic_area_display && (
                        <div className="topic-proof">
                          <p className="selection-proof">
                            Your topic was matched to{" "}
                            <strong>{topicRoute.topic_area_display}</strong>, one of
                            the three areas of the National 5 course, so every
                            question from here comes from the{" "}
                            {topicRoute.concepts.length} verified concepts in it
                            {topicRoute.topic_area_blurb
                              ? `: ${topicRoute.topic_area_blurb}`
                              : ""}
                            .
                          </p>
                          {topicRoute.topic_area &&
                            AREA_EXAM_EXAMPLES[topicRoute.topic_area] && (
                              <p className="exam-example">
                                {AREA_EXAM_EXAMPLES[topicRoute.topic_area]}
                              </p>
                            )}
                        </div>
                      )}
                      <div className="first-move">
                        <p className="micro-label">Your first move</p>
                        <h1 id="folio-title">{microStep.micro_step}</h1>
                        <p>{microStep.nudge_text}</p>
                      </div>
                      <div className="scene-actions">
                        <button
                          className="primary-action"
                          type="button"
                          disabled={pending !== null}
                          onClick={() => void chooseDiagnostic()}
                        >
                          I did this
                          <span className="button-island" aria-hidden="true">
                            <Check size={18} weight="bold" />
                          </span>
                        </button>
                        <button
                          className="secondary-action"
                          type="button"
                          disabled={pending !== null}
                          onClick={() => void regenerateMicroStep()}
                        >
                          Simplify it
                        </button>
                      </div>

                      <div className="tool-ask">
                        <p className="micro-label">
                          Or tell me what you would rather do
                        </p>
                        <p className="tool-ask-intro">
                          Gemma decides the next action itself, by calling one of
                          the tools this app exposes. It chooses the action; the
                          question still comes from the verified bank.
                        </p>
                        <label className="sr-only" htmlFor="ask-gemma">
                          What would you rather do?
                        </label>
                        <input
                          id="ask-gemma"
                          value={askText}
                          onChange={(event) => setAskText(event.target.value)}
                          maxLength={200}
                          placeholder="Am I actually getting any better at this?"
                        />
                        <button
                          className="secondary-action"
                          type="button"
                          disabled={pending !== null}
                          onClick={() => void askGemma()}
                        >
                          Let Gemma decide
                        </button>

                        {decisionNote}

                        {progressPanel && (
                          <div className="progress-panel">
                            <span>Your record</span>
                            <strong>
                              {progressPanel.streak_count} study days ·{" "}
                              {progressPanel.questions_attempted} questions
                              attempted
                            </strong>
                            <ul>
                              {progressPanel.concepts.map((entry) => (
                                <li key={entry.concept}>
                                  <span>{entry.display}</span>
                                  <strong>
                                    {formatPercent(entry.confidence)}
                                  </strong>
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    </div>
                  )}

                  {stage === "diagnostic" && diagnostic && (
                    <div className="scene-content diagnostic-scene">
                      <p className="micro-label">
                        {diagnostic.topic_area_display
                          ? `${diagnostic.topic_area_display} — `
                          : ""}
                        {diagnostic.concept_display ??
                          humaniseConcept(diagnostic.concept_tested)}
                      </p>
                      <h1 id="folio-title">{diagnostic.question}</h1>
                      <div className="paper-instruction">
                        <PencilSimpleLine size={22} weight="light" aria-hidden="true" />
                        <p>
                          Work this on paper. Include every line; it should take
                          under three minutes.
                        </p>
                      </div>
                      <p className="selection-proof">
                        Selected because{" "}
                        <strong>
                          {diagnostic.concept_display ??
                            humaniseConcept(diagnostic.concept_tested)}
                        </strong>{" "}
                        is currently the lowest-confidence concept
                        {weakestConcept
                          ? ` at ${formatPercent(weakestConcept[1])}`
                          : ""}
                        {diagnostic.topic_area_display
                          ? `, and it sits in ${diagnostic.topic_area_display} on the National 5 course`
                          : ""}
                        .
                      </p>
                      {diagnostic.topic_area &&
                        AREA_EXAM_EXAMPLES[diagnostic.topic_area] && (
                          <p className="exam-example">
                            {AREA_EXAM_EXAMPLES[diagnostic.topic_area]}
                          </p>
                        )}
                      {decisionNote}
                      <button
                        className="primary-action"
                        type="button"
                        onClick={() => setStage("photo")}
                      >
                        Photograph my working
                        <span className="button-island" aria-hidden="true">
                          <Camera size={18} weight="light" />
                        </span>
                      </button>
                    </div>
                  )}

                  {stage === "photo" && diagnostic && (
                    <div className="scene-content photo-scene">
                      <p className="micro-label">Your working</p>
                      <h1 id="folio-title">
                        {selectedFile ? "Check the whole page is visible." : "Take a clear photograph."}
                      </h1>
                      <p className="scene-intro">
                        Keep the page flat, fill the frame, and include every
                        line. An unreadable photo never changes your profile.
                      </p>

                      {previewUrl ? (
                        <div className="photo-preview">
                          <Image
                            src={previewUrl}
                            alt="Selected photograph of handwritten working"
                            width={960}
                            height={720}
                            unoptimized
                          />
                          <button
                            type="button"
                            onClick={() => cameraInputRef.current?.click()}
                          >
                            Retake
                          </button>
                        </div>
                      ) : (
                        <div className="capture-well">
                          <Camera size={34} weight="light" aria-hidden="true" />
                          <p>Handwriting and every calculation line</p>
                          <span>JPEG, PNG, or WebP · up to 10 MiB</span>
                        </div>
                      )}

                      <input
                        className="sr-only"
                        ref={cameraInputRef}
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        capture="environment"
                        onChange={(event) => selectPhoto(event.target.files?.[0])}
                      />
                      <input
                        className="sr-only"
                        ref={libraryInputRef}
                        type="file"
                        accept="image/jpeg,image/png,image/webp"
                        onChange={(event) => selectPhoto(event.target.files?.[0])}
                      />

                      <div className="capture-actions">
                        <button
                          className="primary-action"
                          type="button"
                          onClick={() => {
                            if (selectedFile) {
                              void gradePhoto();
                            } else {
                              cameraInputRef.current?.click();
                            }
                          }}
                          disabled={pending !== null}
                        >
                          {selectedFile ? "Read this page" : "Open camera"}
                          <span className="button-island" aria-hidden="true">
                            {selectedFile ? (
                              <ArrowUpRight size={18} weight="light" />
                            ) : (
                              <Camera size={18} weight="light" />
                            )}
                          </span>
                        </button>
                        <button
                          className="secondary-action"
                          type="button"
                          onClick={() => libraryInputRef.current?.click()}
                        >
                          <FileImage size={17} weight="light" aria-hidden="true" />
                          Choose from library
                        </button>
                      </div>
                    </div>
                  )}

                  {stage === "review" && diagnostic && photoResult && (
                    <div className="scene-content review-scene">
                      <p className="micro-label">Review</p>
                      <h1 id="folio-title">
                        {photoResult.correct
                          ? "That holds together."
                          : "The first slip is here."}
                      </h1>
                      <div className="transcription-block">
                        <span>Read from your page</span>
                        <p>{photoResult.transcription}</p>
                      </div>
                      {!photoResult.correct && photoResult.error_line !== "none" && (
                        <div className="error-line">
                          <span>First line to revisit</span>
                          <strong>{photoResult.error_line}</strong>
                        </div>
                      )}
                      <p className="review-explanation">{photoResult.explanation}</p>

                      {/* Review: the feedback showed what went wrong but never
                          why. The rule comes from steps.CONCEPT_RULES, not the
                          model -- see the note on schemas.FIND_ERROR. */}
                      {photoResult.rule && (
                        <div className="rule-note">
                          <span>The rule to remember</span>
                          <p>{photoResult.rule}</p>
                        </div>
                      )}
                      <div className="profile-shift">
                        <span>{humaniseConcept(diagnostic.concept_tested)}</span>
                        <strong>
                          {previousConfidence !== undefined
                            ? formatPercent(previousConfidence)
                            : "—"}{" "}
                          <span aria-hidden="true">→</span>{" "}
                          {formatPercent(
                            photoResult.weak_concepts[diagnostic.concept_tested] ?? 0,
                          )}
                        </strong>
                        <p>Your learner profile now reflects this check.</p>
                      </div>
                      <div className="scene-actions">
                        <button
                          className="primary-action"
                          type="button"
                          disabled={pending !== null}
                          onClick={() => void completeSession()}
                        >
                          Complete this study step
                          <span className="button-island" aria-hidden="true">
                            <Check size={18} weight="bold" />
                          </span>
                        </button>
                        {!photoResult.correct && (
                          <button
                            className="secondary-action"
                            type="button"
                            onClick={() => setStage("photo")}
                          >
                            Try the line again
                          </button>
                        )}
                      </div>
                    </div>
                  )}

                  {stage === "complete" && profile && (
                    <div className="scene-content reflection-scene">
                      <div className="quiet-check" aria-hidden="true">
                        <Check size={30} weight="light" />
                      </div>
                      <p className="micro-label">
                        {reflection ? "What I have learned about you" : "Reflection added"}
                      </p>
                      <h1 id="folio-title">One useful step is now part of the picture.</h1>
                      <p className="scene-intro">
                        {changedConcept && previousConfidence !== undefined
                          ? `${humaniseConcept(changedConcept)} moved from ${formatPercent(
                              previousConfidence,
                            )} to ${formatPercent(profile.weak_concepts[changedConcept])} after today’s check.`
                          : "Today’s completion is now part of the learner profile."}
                      </p>

                      {reflection && (
                        <div className="reflection-body">
                          <p className="reflection-pattern">
                            {reflection.pattern_noticed}
                          </p>
                          <div className="reflection-strength">
                            <span>What has improved</span>
                            <p>{reflection.strength}</p>
                          </div>
                          <p className="reflection-closing">
                            {reflection.closing_line}
                          </p>
                        </div>
                      )}

                      <div className="completion-record">
                        <span>Study rhythm</span>
                        <strong>{profile.streak_count} study days</strong>
                        <p>
                          {reflection?.progress.next_focus
                            ? `Next session starts on ${reflection.progress.next_focus.display}, your lowest-confidence concept at ${formatPercent(
                                reflection.progress.next_focus.confidence,
                              )}.`
                            : "The next intervention will read this updated record before it suggests anything."}
                        </p>
                      </div>
                      <div className="scene-actions">
                        <button
                          className="primary-action"
                          type="button"
                          onClick={resetFrontendSession}
                        >
                          Begin another check
                          <span className="button-island" aria-hidden="true">
                            <ArrowUpRight size={18} weight="light" />
                          </span>
                        </button>
                        <Link className="secondary-action" href="/">
                          <ArrowLeft size={17} weight="light" aria-hidden="true" />
                          Return to the story
                        </Link>
                      </div>
                    </div>
                  )}
                </motion.div>
              </AnimatePresence>

              {pending && (
                <div className="model-status" role="status" aria-live="polite">
                  <span className="status-orbit" aria-hidden="true" />
                  <div>
                    <strong>{pending.label}</strong>
                    <span>{elapsed}s elapsed</span>
                  </div>
                </div>
              )}

              {notice && (
                <div className="inline-notice" role="alert">
                  <span aria-hidden="true">i</span>
                  <p>{notice}</p>
                  <button type="button" onClick={() => setNotice(null)}>
                    Dismiss
                  </button>
                </div>
              )}
            </div>
          </FolioShell>
        </section>
      </div>
    </main>
  );
};
