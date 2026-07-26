"use client";

import { useReducedMotion } from "motion/react";
import type { MouseEvent, ReactNode } from "react";

// The browser's native smooth scroll crosses this page in roughly a third of a
// second, which review flagged as too fast to follow -- the eye arrives after
// the page has already stopped. Just over a second, eased, tracks it.
const DURATION_MS = 1150;

// Clears the sticky header so the target heading is not hidden underneath it.
const HEADER_OFFSET = 76;

const easeInOutCubic = (t: number): number =>
  t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

interface AnchorLinkProps {
  href: string;
  className?: string;
  children: ReactNode;
  /** Runs on every click, including one that falls through to navigation --
   * the mobile menu uses it to close itself either way. */
  onClick?: () => void;
}

/** An in-page anchor that scrolls at a readable pace instead of instantly. */
export const AnchorLink = ({ href, className, children, onClick }: AnchorLinkProps) => {
  const reduceMotion = useReducedMotion();

  const handleClick = (event: MouseEvent<HTMLAnchorElement>): void => {
    onClick?.();
    const id = href.split("#")[1];
    if (!id) return;
    const target = document.getElementById(id);
    // No such target on this page (the header renders on every route), so let
    // the browser navigate normally rather than swallowing the click.
    if (!target) return;

    event.preventDefault();
    const from = window.scrollY;
    const to = target.getBoundingClientRect().top + from - HEADER_OFFSET;

    if (reduceMotion) {
      window.scrollTo({ top: to, behavior: "auto" });
      return;
    }

    const startedAt = performance.now();
    const step = (now: number): void => {
      const progress = Math.min((now - startedAt) / DURATION_MS, 1);
      // behavior "auto" is explicit: html carries scroll-behavior: smooth, which
      // would otherwise fight this animation on every frame.
      window.scrollTo({
        top: from + (to - from) * easeInOutCubic(progress),
        behavior: "auto",
      });
      if (progress < 1) window.requestAnimationFrame(step);
    };
    window.requestAnimationFrame(step);
  };

  return (
    <a className={className} href={href} onClick={handleClick}>
      {children}
    </a>
  );
};
