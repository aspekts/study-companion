"use client";

import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";

import { AnchorLink } from "@/components/anchor-link";
import { BrandMark } from "@/components/brand-mark";
import { ArrowUpRight } from "@/components/glyph";

// "Begin a session" used to sit here too, competing with the call to action
// beside it for the same click. One clear way in reads better than two.
const NAV_ITEMS = [
  { href: "/#how-it-works", label: "How it works" },
  { href: "/#memory", label: "What it remembers" },
] as const;

export const SiteHeader = () => {
  const pathname = usePathname();
  const reduceMotion = useReducedMotion();
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      <header className="site-header">
        <div className="nav-island">
          <BrandMark />
          <nav className="desktop-nav" aria-label="Primary navigation">
            {NAV_ITEMS.map((item) => (
              <AnchorLink key={item.href} href={item.href}>
                {item.label}
              </AnchorLink>
            ))}
          </nav>
          <Link className="nav-cta" href="/onboarding">
            Start a session
            <span className="button-island" aria-hidden="true">
              <ArrowUpRight size={16} />
            </span>
          </Link>
          <button
            className="menu-trigger"
            type="button"
            aria-expanded={isOpen}
            aria-controls="mobile-menu"
            aria-label={isOpen ? "Close navigation" : "Open navigation"}
            onClick={() => setIsOpen((current: boolean) => !current)}
          >
            <span className={isOpen ? "menu-line menu-line-one open" : "menu-line menu-line-one"} />
            <span className={isOpen ? "menu-line menu-line-two open" : "menu-line menu-line-two"} />
          </button>
        </div>
      </header>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            id="mobile-menu"
            className="mobile-menu"
            initial={reduceMotion ? false : { opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.35, ease: [0.16, 1, 0.3, 1] }}
          >
            <nav aria-label="Mobile navigation">
              {NAV_ITEMS.map((item, index: number) => (
                <motion.div
                  key={item.href}
                  initial={reduceMotion ? false : { opacity: 0, y: 40 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{
                    duration: 0.65,
                    delay: reduceMotion ? 0 : 0.08 + index * 0.07,
                    ease: [0.16, 1, 0.3, 1],
                  }}
                >
                  <AnchorLink
                    className={pathname === item.href ? "active" : undefined}
                    href={item.href}
                    onClick={() => setIsOpen(false)}
                  >
                    <span>0{index + 1}</span>
                    {item.label}
                  </AnchorLink>
                </motion.div>
              ))}
            </nav>
            <p>Adapted with Gemma 4 · Built in Aberdeen</p>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};
