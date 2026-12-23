import { useEffect, useRef, useState } from "react";
import { ArrowUp, Square } from "lucide-react";
import { cn } from "../../utils/cn";

const MAX_LENGTH = 2000;

interface ComposerProps {
  isLoading: boolean;
  onSend: (question: string) => void;
  onCancel: () => void;
  autoFocus?: boolean;
  centered?: boolean;
}

export function Composer({
  isLoading,
  onSend,
  onCancel,
  autoFocus = false,
  centered = false,
}: ComposerProps) {
  const [value, setValue] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (autoFocus) textareaRef.current?.focus();
  }, [autoFocus]);

  useEffect(() => {
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 180)}px`;
  }, [value]);

  const trimmed = value.trim();
  const canSend = trimmed.length >= 3 && trimmed.length <= MAX_LENGTH && !isLoading;

  const submit = () => {
    if (!canSend) return;
    onSend(trimmed);
    setValue("");
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

  return (
    <div className={cn("w-full", centered ? "max-w-2xl mx-auto" : "max-w-3xl mx-auto")}>
      <div className="relative flex items-end gap-2 rounded-2xl border border-[var(--border-strong)] bg-[var(--bg-elevated)] shadow-xs focus-within:border-[var(--accent)] focus-within:ring-2 focus-within:ring-[var(--accent)]/15 transition-all px-3.5 py-2.5">
        <textarea
          ref={textareaRef}
          rows={1}
          value={value}
          maxLength={MAX_LENGTH}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about IBM WebSphere, DB2, DataPower, MQ, or watsonx…"
          aria-label="Ask a technical support question"
          className="flex-1 resize-none bg-transparent text-[15px] leading-relaxed text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none max-h-[180px] py-1"
        />

        {isLoading ? (
          <button
            type="button"
            onClick={onCancel}
            aria-label="Stop generating"
            className="inline-flex items-center justify-center w-9 h-9 rounded-xl shrink-0 bg-[var(--bg-hover)] text-[var(--text-primary)] hover:bg-[var(--border-subtle)] transition-colors cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]/50"
          >
            <Square className="w-3.5 h-3.5 fill-current" />
          </button>
        ) : (
          <button
            type="button"
            onClick={submit}
            disabled={!canSend}
            aria-label="Send question"
            className={cn(
              "inline-flex items-center justify-center w-9 h-9 rounded-xl shrink-0 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]/50",
              canSend
                ? "bg-[var(--accent)] text-white hover:bg-[var(--accent-hover)] cursor-pointer"
                : "bg-[var(--bg-surface)] text-[var(--text-muted)] cursor-not-allowed border border-[var(--border-subtle)]",
            )}
          >
            <ArrowUp className="w-4 h-4" />
          </button>
        )}
      </div>

      <div className="flex items-center justify-between gap-2 mt-2 px-1">
        <p className="text-[11.5px] text-[var(--text-muted)]">
          Grounded in IBM documentation. Each question is answered independently.
        </p>
        {value.length > 1600 && (
          <span
            className={cn(
              "text-[11px] tabular-nums shrink-0",
              value.length >= MAX_LENGTH ? "text-red-500" : "text-[var(--text-muted)]",
            )}
          >
            {value.length}/{MAX_LENGTH}
          </span>
        )}
      </div>
    </div>
  );
}
