import { useEffect, useRef } from "react";
import { BookOpen, FileCode2, FileText, X } from "lucide-react";
import type { SourceCitation } from "../../types/chat";
import { cn } from "../../utils/cn";
import { formatPageLabel } from "../../utils/citations";
import { Badge } from "../ui/Badge";
import { Button } from "../ui/Button";

interface SourcePanelProps {
  open: boolean;
  citations: SourceCitation[];
  selectedRef: string | null;
  onSelectRef: (sourceRef: string) => void;
  onClose: () => void;
}

function FormatIcon({ format }: { format: SourceCitation["sourceFormat"] }) {
  if (format === "pdf") return <BookOpen className="w-3.5 h-3.5 shrink-0" />;
  if (format === "html" || format === "markdown") return <FileCode2 className="w-3.5 h-3.5 shrink-0" />;
  return <FileText className="w-3.5 h-3.5 shrink-0" />;
}

export function SourcePanel({
  open,
  citations,
  selectedRef,
  onSelectRef,
  onClose,
}: SourcePanelProps) {
  const cardRefs = useRef<Map<string, HTMLElement>>(new Map());

  useEffect(() => {
    if (!open || !selectedRef) return;
    const el = cardRefs.current.get(selectedRef);
    el?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [open, selectedRef]);

  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <>
      {/* Mobile / tablet backdrop */}
      <div
        className="fixed inset-0 z-30 bg-black/30 lg:hidden"
        aria-hidden="true"
        onClick={onClose}
      />

      <aside
        aria-label="Sources panel"
        className={cn(
          "fixed right-0 top-0 bottom-0 z-40 w-[min(380px,92vw)] lg:static lg:z-0 lg:w-[360px] lg:shrink-0",
          "flex flex-col border-l border-[var(--border-subtle)] bg-[var(--bg-surface)] h-full",
        )}
      >
        <div className="flex items-center justify-between px-4 h-14 border-b border-[var(--border-subtle)] shrink-0">
          <div className="flex items-center gap-2 min-w-0">
            <h2 className="text-sm font-semibold text-[var(--text-primary)] truncate">
              Sources
            </h2>
            <Badge variant="neutral">{citations.length}</Badge>
          </div>
          <Button
            size="icon"
            variant="ghost"
            onClick={onClose}
            aria-label="Close sources panel"
          >
            <X className="w-4 h-4" />
          </Button>
        </div>

        <div className="flex-1 overflow-y-auto p-3 space-y-2.5">
          {citations.length === 0 ? (
            <p className="text-xs text-[var(--text-muted)] px-2 py-6 text-center">
              No cited sources for this response.
            </p>
          ) : (
            citations.map((cite) => {
              const isSelected = selectedRef === cite.sourceRef;
              const pageLabel = formatPageLabel(cite.page, cite.sourcePages);
              return (
                <article
                  key={cite.sourceRef}
                  ref={(node) => {
                    if (node) cardRefs.current.set(cite.sourceRef, node);
                    else cardRefs.current.delete(cite.sourceRef);
                  }}
                  onClick={() => onSelectRef(cite.sourceRef)}
                  className={cn(
                    "rounded-xl border p-3.5 transition-colors duration-150 cursor-pointer bg-[var(--bg-elevated)]",
                    isSelected
                      ? "border-[var(--accent)] ring-1 ring-[var(--accent)]/25"
                      : "border-[var(--border-subtle)] hover:border-[var(--border-strong)]",
                  )}
                >
                  <div className="flex items-start gap-2.5">
                    <span
                      className={cn(
                        "inline-flex items-center justify-center shrink-0 w-5 h-5 mt-0.5 text-[11px] font-semibold rounded",
                        isSelected
                          ? "bg-[var(--accent)] text-white"
                          : "bg-[var(--accent-soft)] text-[var(--accent-text)] border border-[var(--accent-border)]",
                      )}
                    >
                      {cite.index}
                    </span>
                    <div className="min-w-0 flex-1">
                      <h3
                        className="text-[13px] font-semibold text-[var(--text-primary)] leading-snug line-clamp-2"
                        title={cite.docId}
                      >
                        {cite.title}
                      </h3>

                      <div className="flex flex-wrap items-center gap-1.5 mt-2">
                        <Badge variant="neutral">
                          <FormatIcon format={cite.sourceFormat} />
                          {cite.knowledgeBase}
                        </Badge>
                        {pageLabel && <Badge variant="accent">{pageLabel}</Badge>}
                      </div>

                      {cite.section && (
                        <p className="text-[11.5px] font-medium text-[var(--text-secondary)] mt-2 truncate">
                          Section: {cite.section}
                        </p>
                      )}

                      {cite.excerptPreview ? (
                        <blockquote className="mt-2.5 text-[12.5px] leading-relaxed text-[var(--text-secondary)] border-l-2 border-[var(--border-strong)] pl-2.5 whitespace-pre-wrap">
                          {cite.excerptPreview}
                        </blockquote>
                      ) : (
                        <p className="mt-2 text-[12px] text-[var(--text-muted)] italic">
                          No preview excerpt available.
                        </p>
                      )}

                      <p
                        className="mt-2 text-[11px] text-[var(--text-muted)] truncate font-mono"
                        title={cite.docId}
                      >
                        {cite.docId}
                      </p>
                    </div>
                  </div>
                </article>
              );
            })
          )}
        </div>
      </aside>
    </>
  );
}
