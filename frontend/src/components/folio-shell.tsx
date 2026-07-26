interface FolioShellProps {
  children: React.ReactNode;
  className?: string;
}

export const FolioShell = ({ children, className = "" }: FolioShellProps) => {
  return (
    <div className={`folio-bezel ${className}`.trim()}>
      <div className="folio-core">{children}</div>
    </div>
  );
};
