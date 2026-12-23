import { useState } from "react";
import {
  AlertCircle,
  AlertTriangle,
  BookOpen,
  Check,
  ChevronDown,
  ChevronUp,
  Copy,
  Layers,
  RotateCcw,
} from "lucide-react";
import type { ChatMessage as ChatMessageType, SourceCitation } from "../../types/chat";
import { cn } from "../../utils/cn";
import { cleanAbstentionText, formatPageLabel } from "../../utils/citations";
import { Badge } from "../ui/Badge";
import { Button } from "../ui/Button";
import { MarkdownRenderer } from "./MarkdownRenderer";

interface ChatMessageProps {
  message: ChatMessageType;
  selectedSourceRef: string | null;
  onSelectCitation: (citation: SourceCitation, messageCitations: SourceCitation[]) => void;
  onOpenSources: (messageCitations: SourceCitation[]) => void;
  onRetry?: (messageId: string) => void;
}

export function ChatMessage({
  message,
  selectedSourceRef,
  onSelectCitation,
  onOpenSources,
  onRetry,
}: ChatMessageProps) {
  const [copied, setCopied] = useState(false);
  const [sourcesExpanded, setSourcesExpanded] = useState(false);

  if (message.role === "user") {
    return (
      <div className="flex justify-end py-3">
        <div className="max-w-[82%] sm:max-w-[75%] rounded-2xl rounded-br-md px-4 py-2.5 bg-[var(--user-bubble)] text-[var(--text-primary)] text-[15px] leading-relaxed whitespace-pre-wrap break-words">
          {message.content}
        </div>
      </div>
    );
  }

  // Error message card
  if (message.error) {
    return (
      <div className="flex gap-3.5 py-4" role="alert">
        <div className="w-7 h-7 rounded-lg bg-[var(--error-bg)] border border-[var(--error-border)] text-[var(--error-text)] flex items-center justify-center shrink-0 mt-0.5">
          <AlertCircle className="w-4 h-4" />
        </div>
        <div className="flex-1 min-w-0 rounded-xl border border-[var(--error-border)] bg-[var(--error-bg)] px-4 py-3">
          <p className="text-sm font-semibold text-[var(--error-text)]">
            {message.error.title}
          </p>
          <p className="text-[13.5px] text-[var(--error-text)]/90 mt-0.5">
            {message.error.message}
          </p>
          {message.error.retryable && onRetry && (
            <Button
              size="sm"
              variant="secondary"
              className="mt-3"
              onClick={() => onRetry(message.id)}
            >
              <RotateCcw className="w-3.5 h-3.5" />
              Retry
            </Button>
          )}
        </div>
      </div>
    );
  }

  const citations = message.citations ?? [];
  const displayContent = message.abstained
    ? cleanAbstentionText(message.content)
    : message.content;

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(displayContent);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  return (
    <div className="flex gap-3.5 py-5">
      <div className="w-7 h-7 rounded-lg bg-[var(--accent-soft)] border border-[var(--accent-border)] text-[var(--accent-text)] flex items-center justify-center shrink-0 mt-0.5">
        <Layers className="w-4 h-4" />
      </div>

      <div className="flex-1 min-w-0 space-y-3">
        {message.abstained ? (
          <div className="rounded-xl border border-[var(--warn-border)] bg-[var(--warn-bg)] px-4 py-3.5 space-y-2">
            <div className="flex items-center gap-2 text-[var(--warn-text)] text-xs font-semibold uppercase tracking-wide">
              <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
              Insufficient Evidence Found
            </div>
            <MarkdownRenderer
              content={displayContent}
              citations={citations}
              selectedSourceRef={selectedSourceRef}
              onSelectCitation={(cite) => onSelectCitation(cite, citations)}
            />
          </div>
        ) : (
          <MarkdownRenderer
            content={displayContent}
            citations={citations}
            selectedSourceRef={selectedSourceRef}
            onSelectCitation={(cite) => onSelectCitation(cite, citations)}
          />
        )}

        {message.warnings && message.warnings.length > 0 && (
          <div className="space-y-1">
            {message.warnings.map((w, i) => (
              <p
                key={i}
                className="flex items-center gap-1.5 text-xs text-[var(--warn-text)]"
              >
                <AlertTriangle className="w-3.5 h-3.5 shrink-0" />
                {w}
              </p>
            ))}
          </div>
        )}

        {/* Message action bar */}
        <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
          <Button
            size="sm"
            variant="ghost"
            onClick={handleCopy}
            aria-label="Copy answer"
            className="text-[var(--text-muted)]"
          >
            {copied ? (
              <>
                <Check className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400" />
                <span>Copied</span>
              </>
            ) : (
              <>
                <Copy className="w-3.5 h-3.5" />
                <span>Copy</span>
              </>
            )}
          </Button>

          {citations.length > 0 && (
            <>
              <Button
                size="sm"
                variant="ghost"
                onClick={() => setSourcesExpanded((v) => !v)}
                aria-expanded={sourcesExpanded}
                className="text-[var(--text-secondary)]"
              >
                <BookOpen className="w-3.5 h-3.5" />
                <span>
                  {citations.length} {citations.length === 1 ? "source" : "sources"}
                </span>
                {sourcesExpanded ? (
                  <ChevronUp className="w-3.5 h-3.5" />
                ) : (
                  <ChevronDown className="w-3.5 h-3.5" />
                )}
              </Button>
              <Button
                size="sm"
                variant="ghost"
                onClick={() => onOpenSources(citations)}
                className="text-[var(--accent-text)]"
              >
                Inspect
              </Button>
            </>
          )}
        </div>

        {/* Inline expandable citation cards */}
        {sourcesExpanded && citations.length > 0 && (
          <div className="grid gap-2 sm:grid-cols-2 pt-1">
            {citations.map((cite) => {
              const pageLabel = formatPageLabel(cite.page, cite.sourcePages);
              return (
                <button
                  key={cite.sourceRef}
                  type="button"
                  onClick={() => onSelectCitation(cite, citations)}
                  className={cn(
                    "text-left rounded-lg border p-2.5 transition-colors cursor-pointer bg-[var(--bg-surface)]",
                    selectedSourceRef === cite.sourceRef
                      ? "border-[var(--accent)]"
                      : "border-[var(--border-subtle)] hover:border-[var(--border-strong)]",
                  )}
                >
                  <div className="flex items-start gap-2">
                    <span className="inline-flex items-center justify-center shrink-0 w-4 h-4 mt-0.5 text-[10px] font-semibold rounded bg-[var(--accent-soft)] text-[var(--accent-text)] border border-[var(--accent-border)]">
                      {cite.index}
                    </span>
                    <div className="min-w-0 flex-1">
                      <p className="text-xs font-medium text-[var(--text-primary)] truncate">
                        {cite.title}
                      </p>
                      <div className="flex flex-wrap items-center gap-1 mt-1">
                        <Badge variant="neutral">{cite.knowledgeBase}</Badge>
                        {pageLabel && <Badge variant="accent">{pageLabel}</Badge>}
                      </div>
                    </div>
                  </div>
                </button>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
