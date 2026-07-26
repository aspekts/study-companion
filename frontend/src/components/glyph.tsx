/* Inline SVG rather than the glyph characters "↗", "↓" and "✓".
 *
 * Those render as full-colour emoji on several platforms (notably Windows and
 * some Android builds), which lands as clip-art next to this typography and was
 * flagged in review. SVG inherits currentColor and the surrounding font size
 * instead, so it stays part of the type rather than decoration on top of it.
 *
 * No hooks, so these work in both server and client components.
 */

interface GlyphProps {
  size?: number;
}

const base = {
  viewBox: "0 0 24 24",
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.7,
  strokeLinecap: "round" as const,
  strokeLinejoin: "round" as const,
  "aria-hidden": true,
  focusable: "false" as const,
};

export const ArrowUpRight = ({ size = 18 }: GlyphProps) => (
  <svg width={size} height={size} {...base}>
    <path d="M7 17 17 7" />
    <path d="M8 7h9v9" />
  </svg>
);

export const ArrowDown = ({ size = 16 }: GlyphProps) => (
  <svg width={size} height={size} {...base}>
    <path d="M12 5v14" />
    <path d="m5 12 7 7 7-7" />
  </svg>
);

export const Check = ({ size = 16 }: GlyphProps) => (
  <svg width={size} height={size} {...base}>
    <path d="m4 12 5 5L20 6" />
  </svg>
);
