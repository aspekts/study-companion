import type { AvoidanceType } from "@/lib/learner-context";

export const AVOIDANCE_LABELS: Record<AvoidanceType, string> = {
  overwhelm: "Too much at once",
  task_aversion: "Hard to begin",
  low_confidence: "Confidence is low",
  perfectionism: "Waiting for perfect",
  distraction: "Attention keeps shifting",
};

export function humaniseConcept(value: string): string {
  return value
    .replaceAll("_", " ")
    .replace(/\b\w/g, (character: string) => character.toUpperCase());
}

export function formatPercent(value: number): string {
  return `${Math.round(value * 100)}%`;
}
