import { useEffect, useRef } from "react";

import { AVOIDANCE_LABELS, formatPercent, humaniseConcept } from "@/lib/labels";
import type { LearnerProfile } from "@/lib/api";

interface MemoryRailProps {
  profile: LearnerProfile | null;
  profileLoading: boolean;
  changedConcept?: string;
  previousConfidence?: number;
  collapseKey?: string;
  /** Concept key -> the question bank's own display name, when a topic is routed. */
  conceptLabels?: Record<string, string>;
  topicLabel?: string | null;
}

const MemoryContent = ({
  profile,
  profileLoading,
  changedConcept,
  previousConfidence,
  conceptLabels,
  topicLabel,
}: MemoryRailProps) => {
  if (profileLoading) {
    return (
      <div className="memory-loading" role="status">
        <span />
        <span />
        <span />
        <p>Opening your study record…</p>
      </div>
    );
  }

  if (!profile) {
    return (
      <p className="muted-copy">
        Your remembered patterns will appear here after the first check-in.
      </p>
    );
  }

  const latestPattern = profile.avoidance_history.at(-1)?.type;
  const concepts = Object.entries(profile.weak_concepts).sort(
    ([, first], [, second]) => first - second,
  );
  const conceptName = (concept: string): string =>
    conceptLabels?.[concept] ?? humaniseConcept(concept);

  // Review asked "how do they know this, and where are my previous topics?" --
  // the rail stated conclusions without ever showing what they were drawn from.
  const checkIns = profile.avoidance_history.length;
  const attempted = profile.seen_questions?.length ?? 0;
  const recent = profile.avoidance_history.slice(-3).reverse();
  const shortDate = (timestamp: string): string => {
    const parsed = new Date(timestamp);
    return Number.isNaN(parsed.getTime())
      ? timestamp.slice(0, 10)
      : parsed.toLocaleDateString("en-GB", { day: "numeric", month: "short" });
  };

  return (
    <>
      <p className="memory-provenance">
        Built from {checkIns} {checkIns === 1 ? "check-in" : "check-ins"} you have
        written and {attempted} {attempted === 1 ? "question" : "questions"} you
        have photographed. Nothing here was assumed.
      </p>
      <div className="memory-lead">
        <p className="micro-label">Current task</p>
        <p>{profile.current_task || "Not chosen yet"}</p>
        {topicLabel && <p className="memory-topic">Topic: {topicLabel}</p>}
      </div>
      <dl className="memory-facts">
        <div>
          <dt>Recent pattern</dt>
          <dd>
            {latestPattern ? AVOIDANCE_LABELS[latestPattern] : "Still noticing"}
          </dd>
        </div>
        <div>
          <dt>Study rhythm</dt>
          <dd>
            {profile.streak_count}{" "}
            {profile.streak_count === 1 ? "study day" : "study days"}
          </dd>
        </div>
      </dl>
      {recent.length > 0 && (
        <div className="previous-sessions">
          <div className="memory-section-heading">
            <p className="micro-label">Your previous check-ins</p>
            <span>Most recent first</span>
          </div>
          <ul>
            {recent.map((entry) => (
              <li key={entry.timestamp}>
                <div>
                  <span>{shortDate(entry.timestamp)}</span>
                  <strong>{AVOIDANCE_LABELS[entry.type]}</strong>
                </div>
                <p>“{entry.raw_text}”</p>
              </li>
            ))}
          </ul>
        </div>
      )}
      <div className="confidence-index">
        <div className="memory-section-heading">
          <p className="micro-label">Concepts we’re watching</p>
          <span>Weakest first</span>
        </div>
        {concepts.map(([concept, confidence]) => {
          const changed = concept === changedConcept;
          return (
            <div className={changed ? "confidence-row changed" : "confidence-row"} key={concept}>
              <div>
                <span>{conceptName(concept)}</span>
                <strong>{formatPercent(confidence)}</strong>
              </div>
              <div
                className="confidence-track"
                role="meter"
                aria-label={`${conceptName(concept)} confidence`}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={Math.round(confidence * 100)}
              >
                <span style={{ transform: `scaleX(${confidence})` }} />
              </div>
              {changed && previousConfidence !== undefined && (
                <p className="confidence-change" aria-live="polite">
                  Updated from {formatPercent(previousConfidence)}
                </p>
              )}
            </div>
          );
        })}
      </div>
    </>
  );
};

export const MemoryRail = (props: MemoryRailProps) => {
  const mobileDetailsRef = useRef<HTMLDetailsElement>(null);

  useEffect(() => {
    if (mobileDetailsRef.current) {
      mobileDetailsRef.current.open = false;
    }
  }, [props.collapseKey]);

  return (
    <>
      <aside className="memory-rail desktop-memory" aria-labelledby="memory-title">
        <div className="memory-heading">
          <p className="eyebrow">Your learning record</p>
          <h2 id="memory-title">What I remember</h2>
        </div>
        <MemoryContent {...props} />
      </aside>

      <details className="mobile-memory" ref={mobileDetailsRef}>
        <summary>
          <span>
            <small>Your learning record</small>
            What I remember
          </span>
          <span className="memory-toggle-icon" aria-hidden="true">
            <svg
              width="15"
              height="15"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinecap="round"
            >
              <path d="M12 5v14" />
              <path d="M5 12h14" />
            </svg>
          </span>
        </summary>
        <div className="mobile-memory-content">
          <MemoryContent {...props} />
        </div>
      </details>
    </>
  );
};
