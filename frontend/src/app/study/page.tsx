import type { Metadata } from "next";

import { StudyFlow } from "@/components/study-flow";

export const metadata: Metadata = {
  title: "Today’s study folio",
  description:
    "Check in, take one small action, work a focused question, and update your learner profile.",
};

export default function StudyPage() {
  return <StudyFlow />;
}
