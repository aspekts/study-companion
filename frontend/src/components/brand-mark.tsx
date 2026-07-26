import Link from "next/link";

interface BrandMarkProps {
  compact?: boolean;
}

export const BrandMark = ({ compact = false }: BrandMarkProps) => {
  return (
    <Link className="brand-mark" href="/" aria-label="Study Companion home">
      <span className="brand-glyph" aria-hidden="true">
        <span />
        <span />
      </span>
      {!compact && <span>Study Companion</span>}
    </Link>
  );
};
