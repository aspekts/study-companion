import { z } from "zod";

export const AvoidanceTypeSchema = z.enum([
  "overwhelm",
  "task_aversion",
  "low_confidence",
  "perfectionism",
  "distraction",
]);

export const ProfileSchema = z.object({
  learner_id: z.string(),
  avoidance_history: z.array(
    z.object({
      timestamp: z.string(),
      type: AvoidanceTypeSchema,
      raw_text: z.string(),
    }),
  ),
  weak_concepts: z.record(z.string(), z.number()),
  streak_count: z.number().int().nonnegative(),
  last_completed_at: z.string().nullable(),
  current_task: z.string().nullable(),
  topic_area: z.string().nullable().optional(),
  seen_questions: z.array(z.string()).optional(),
});

export const CheckInSchema = z.object({
  type: AvoidanceTypeSchema,
  confidence: z.number().min(0).max(1),
  one_sentence_reason: z.string(),
});

export const MicroStepSchema = z.object({
  micro_step: z.string(),
  nudge_text: z.string(),
});

// What the learner typed, routed to one SQA topic area. The concepts listed
// back are exactly what the bank can serve for that area, so the UI can show
// what the session will cover without guessing.
export const TopicRouteSchema = z.object({
  topic_area: z.string().nullable(),
  topic_area_display: z.string().nullable(),
  topic_area_blurb: z.string().nullable(),
  concepts: z.array(z.object({ concept: z.string(), display: z.string() })),
  focus_concept: z.string().nullable(),
  one_sentence_reason: z.string(),
  current_task: z.string().nullable(),
  weak_concepts: z.record(z.string(), z.number()),
});

export const DiagnosticSchema = z.object({
  question: z.string(),
  concept_tested: z.string(),
  correct_answer: z.string(),
  // Added with the National 5 bank; optional so a rolled-back backend still parses.
  concept_display: z.string().optional(),
  topic_area: z.string().optional(),
  topic_area_display: z.string().optional(),
  question_id: z.string().optional(),
});

export const PhotoResultSchema = z.object({
  status: z.enum(["unreadable", "graded"]),
  extracted_answer: z.string(),
  correct: z.boolean(),
  error_line: z.string(),
  explanation: z.string(),
  // The teaching half of the feedback. Optional so a rolled-back backend still
  // parses; empty when the answer was right and no error call was made.
  rule: z.string().optional(),
  concept_understood: z.boolean(),
  transcription: z.string(),
  weak_concepts: z.record(z.string(), z.number()),
});

export const CompleteSchema = z.object({
  streak_count: z.number().int().nonnegative(),
  last_completed_at: z.string(),
});

export const ProgressSchema = z.object({
  streak_count: z.number().int().nonnegative(),
  last_completed_at: z.string().nullable(),
  questions_attempted: z.number().int().nonnegative(),
  topic_area: z.string().nullable(),
  topic_area_display: z.string().nullable(),
  concepts: z.array(
    z.object({
      concept: z.string(),
      display: z.string(),
      confidence: z.number(),
    }),
  ),
  next_focus: z
    .object({
      concept: z.string(),
      display: z.string(),
      confidence: z.number(),
    })
    .nullable(),
});

// Gemma's own choice of what to do next, made as a native tool call. Exactly one
// of question/micro_step/progress is filled, matching `tool`; `fallback` is true
// when the model answered in prose and the backend defaulted to a question
// rather than stalling the session.
export const DecisionSchema = z.object({
  tool: z.enum(["serve_practice_question", "give_micro_step", "show_progress"]),
  tool_args: z.record(z.string(), z.unknown()),
  fallback: z.boolean(),
  question: DiagnosticSchema.nullable(),
  micro_step: MicroStepSchema.nullable(),
  progress: ProgressSchema.nullable(),
});

// The closing "what I've learned about you". The three prose fields come from
// Gemma; every number arrives in `progress`, computed from the profile.
export const ReflectionSchema = z.object({
  pattern_noticed: z.string(),
  strength: z.string(),
  closing_line: z.string(),
  progress: ProgressSchema,
});

const ApiErrorSchema = z.object({
  error: z.string(),
});

export type LearnerProfile = z.infer<typeof ProfileSchema>;
export type CheckInResult = z.infer<typeof CheckInSchema>;
export type MicroStepResult = z.infer<typeof MicroStepSchema>;
export type DiagnosticResult = z.infer<typeof DiagnosticSchema>;
export type TopicRoute = z.infer<typeof TopicRouteSchema>;
export type PhotoResult = z.infer<typeof PhotoResultSchema>;
export type CompleteResult = z.infer<typeof CompleteSchema>;
export type Progress = z.infer<typeof ProgressSchema>;
export type Decision = z.infer<typeof DecisionSchema>;
export type Reflection = z.infer<typeof ReflectionSchema>;

interface ApiOptions extends RequestInit {
  timeoutMs?: number;
}

export async function apiRequest<T>(
  path: string,
  schema: z.ZodType<T>,
  options: ApiOptions = {},
): Promise<T> {
  const { timeoutMs = 60_000, ...requestOptions } = options;
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(`/api${path}`, {
      ...requestOptions,
      signal: controller.signal,
      headers:
        requestOptions.body instanceof FormData
          ? requestOptions.headers
          : {
              "Content-Type": "application/json",
              ...requestOptions.headers,
            },
    });

    const body: unknown = await response.json().catch(() => null);
    if (!response.ok) {
      const parsedError = ApiErrorSchema.safeParse(body);
      throw new Error(
        parsedError.success
          ? parsedError.data.error
          : "The request could not be completed. Try again.",
      );
    }
    return schema.parse(body);
  } catch (error: unknown) {
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new Error("This is taking longer than expected. Please try again.");
    }
    if (error instanceof z.ZodError) {
      throw new Error("The response was incomplete. Please try again.");
    }
    throw error;
  } finally {
    window.clearTimeout(timeout);
  }
}

export function errorMessage(error: unknown): string {
  return error instanceof Error
    ? error.message
    : "The request could not be completed. Try again.";
}
