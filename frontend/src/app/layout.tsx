import type { Metadata, Viewport } from "next";
import {
  Atkinson_Hyperlegible_Next,
  Literata,
} from "next/font/google";

import "./globals.css";

const bodyFont = Atkinson_Hyperlegible_Next({
  subsets: ["latin"],
  variable: "--font-body",
  display: "swap",
});

const displayFont = Literata({
  subsets: ["latin"],
  variable: "--font-display",
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "Study Companion",
    template: "%s · Study Companion",
  },
  description:
    "A Gemma 4 study companion that learns what gets in the way and makes the next move smaller.",
  applicationName: "Study Companion",
};

export const viewport: Viewport = {
  colorScheme: "light",
  themeColor: "#f8f4e9",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      data-scroll-behavior="smooth"
      className={`${bodyFont.variable} ${displayFont.variable}`}
    >
      <body>{children}</body>
    </html>
  );
}
