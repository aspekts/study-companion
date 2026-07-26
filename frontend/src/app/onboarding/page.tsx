import type { Metadata } from "next";

import { OnboardingFlow } from "@/components/onboarding-flow";

export const metadata: Metadata = {
  title: "Shape your first session",
  description:
    "Tell Study Companion what you are working on and what makes starting difficult.",
};

export default function OnboardingPage() {
  return <OnboardingFlow />;
}
