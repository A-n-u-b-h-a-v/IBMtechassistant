import { useEffect, useState } from "react";
import { Layers, Square } from "lucide-react";
import { Button } from "../ui/Button";

interface LoadingMessageProps {
  onCancel: () => void;
}

export function LoadingMessage({ onCancel }: LoadingMessageProps) {
  const [elapsedS, setElapsedS] = useState(0);

  useEffect(() => {
    const start = Date.now();
    const id = window.setInterval(() => {
      setElapsedS(Math.floor((Date.now() - start) / 1000));
    }, 1000);
    return () => window.clearInterval(id);
  }, []);

  const stageLabel =
    elapsedS < 3
      ? "Searching IBM documentation…"
      : elapsedS < 10
        ? "Generating grounded answer…"
        : "Verifying answer against sources…";

  return (
    <div className="flex gap-3.5 py-5" role="status" aria-live="polite">
      <div className="w-7 h-7 rounded-lg bg-[var(--accent-soft)] border border-[var(--accent-border)] text-[var(--accent-text)] flex items-center justify-center shrink-0 mt-0.5">
        <Layers className="w-4 h-4" />
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between gap-3">
          <div className="flex items-center gap-2.5 text-sm text-[var(--text-secondary)]">
            <span className="flex items-center gap-1" aria-hidden="true">
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] typing-dot" />
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] typing-dot" />
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] typing-dot" />
            </span>
            <span>{stageLabel}</span>
            {elapsedS > 0 && (
              <span className="text-xs text-[var(--text-muted)] tabular-nums">
                {elapsedS}s
              </span>
            )}
          </div>
          <Button
            size="sm"
            variant="ghost"
            onClick={onCancel}
            aria-label="Cancel request"
          >
            <Square className="w-3 h-3 fill-current" />
            Stop
          </Button>
        </div>
        <p className="text-xs text-[var(--text-muted)] mt-1">
          Responses are verified before display and returned once complete.
        </p>
      </div>
    </div>
  );
}
