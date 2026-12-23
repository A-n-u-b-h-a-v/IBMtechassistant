import { cn } from "../../utils/cn";
import type { SourceCitation } from "../../types/chat";

interface CitationChipProps {
  citation: SourceCitation;
  active?: boolean;
  onSelect: (citation: SourceCitation) => void;
}

export function CitationChip({ citation, active, onSelect }: CitationChipProps) {
  return (
    <button
      type="button"
      onClick={() => onSelect(citation)}
      title={`${citation.title} (${citation.knowledgeBase})`}
      aria-label={`View source ${citation.index}: ${citation.title}`}
      className={cn(
        "inline-flex items-center justify-center align-baseline mx-0.5 min-w-[1.25rem] h-[1.15rem] px-1 text-[11px] font-semibold leading-none rounded border transition-colors duration-150 cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]/50",
        active
          ? "bg-[var(--accent)] text-white border-[var(--accent)]"
          : "bg-[var(--accent-soft)] text-[var(--accent-text)] border-[var(--accent-border)] hover:bg-[var(--accent)] hover:text-white hover:border-[var(--accent)]",
      )}
    >
      {citation.index}
    </button>
  );
}
