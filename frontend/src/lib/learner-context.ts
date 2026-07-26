export const LEARNER_CONTEXT_KEY = "study-companion:learner-context";

export interface LearnerContext {
  name: string;
  task: string;
  blocker: AvoidanceType;
  blockerLabel: string;
  checkInSeed: string;
}

export type AvoidanceType =
  | "overwhelm"
  | "task_aversion"
  | "low_confidence"
  | "perfectionism"
  | "distraction";

export const BLOCKER_OPTIONS: ReadonlyArray<{
  id: AvoidanceType;
  label: string;
  description: string;
  checkInSeed: string;
}> = [
  {
    id: "overwhelm",
    label: "Too much at once",
    description: "The whole task arrives in your head before the first step.",
    checkInSeed: "There is so much to do that I do not know where to begin.",
  },
  {
    id: "task_aversion",
    label: "Hard to begin",
    description: "You can picture doing it, but opening the work feels heavy.",
    checkInSeed: "I know what I need to do, but I keep avoiding starting.",
  },
  {
    id: "low_confidence",
    label: "Confidence is low",
    description: "You expect to get stuck before you have given it a try.",
    checkInSeed: "I am worried I will get this wrong, so I have not started.",
  },
  {
    id: "perfectionism",
    label: "Waiting for perfect",
    description: "A rough attempt feels uncomfortable, even when it would help.",
    checkInSeed: "I keep waiting until I can do this properly instead of beginning.",
  },
  {
    id: "distraction",
    label: "Attention keeps shifting",
    description: "The task loses the competition for your attention.",
    checkInSeed: "I keep switching away from this whenever I try to focus.",
  },
];

export function readLearnerContext(): LearnerContext | null {
  try {
    const stored = window.localStorage.getItem(LEARNER_CONTEXT_KEY);
    if (!stored) return null;
    const parsed: unknown = JSON.parse(stored);
    if (
      typeof parsed !== "object" ||
      parsed === null ||
      !("task" in parsed) ||
      !("checkInSeed" in parsed)
    ) {
      return null;
    }
    return parsed as LearnerContext;
  } catch {
    return null;
  }
}

export function saveLearnerContext(context: LearnerContext): void {
  window.localStorage.setItem(LEARNER_CONTEXT_KEY, JSON.stringify(context));
}
