import { ArrowUpRight, Layers } from "lucide-react";
import { Composer } from "./Composer";

const SUGGESTED_QUESTIONS = [
  "Why does WebSphere Application Server fail with AMQ9208 when connecting to MQ?",
  "Which classification algorithms are available for custom watsonx classification models?",
  "How does DataPower Standby Control handle virtual IP failover across Ethernet interfaces?",
  "What causes DB2 UDB JDBC connection pool timeouts under WebSphere workloads?",
];

interface EmptyStateProps {
  isLoading: boolean;
  onSend: (question: string) => void;
  onCancel: () => void;
}

export function EmptyState({ isLoading, onSend, onCancel }: EmptyStateProps) {
  return (
    <div className="flex-1 flex flex-col justify-center px-4 sm:px-6 py-10 max-w-3xl w-full mx-auto">
      <div className="text-center mb-8">
        <div className="inline-flex items-center justify-center w-11 h-11 rounded-2xl bg-[var(--accent)] text-white shadow-sm mb-4">
          <Layers className="w-5 h-5" />
        </div>
        <h1 className="text-2xl sm:text-[28px] font-semibold tracking-tight text-[var(--text-primary)]">
          TechAssist AI
        </h1>
        <p className="mt-2 text-[15px] text-[var(--text-secondary)] max-w-md mx-auto">
          Ask technical support questions across IBM TechQA, watsonx documentation, and IBM Redbooks with verifiable source citations.
        </p>
      </div>

      <Composer
        isLoading={isLoading}
        onSend={onSend}
        onCancel={onCancel}
        autoFocus
        centered
      />

      <div className="mt-7 max-w-2xl w-full mx-auto">
        <p className="text-[11.5px] font-medium text-[var(--text-muted)] uppercase tracking-wider mb-2.5 px-1">
          Suggested questions
        </p>
        <div className="grid gap-2 sm:grid-cols-2">
          {SUGGESTED_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              disabled={isLoading}
              onClick={() => onSend(q)}
              className="group text-left flex items-start justify-between gap-2.5 p-3.5 rounded-xl border border-[var(--border-subtle)] bg-[var(--bg-surface)] hover:bg-[var(--bg-hover)] hover:border-[var(--border-strong)] transition-colors cursor-pointer disabled:opacity-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--accent)]/50"
            >
              <span className="text-[13px] leading-snug text-[var(--text-secondary)] group-hover:text-[var(--text-primary)]">
                {q}
              </span>
              <ArrowUpRight className="w-3.5 h-3.5 shrink-0 mt-0.5 text-[var(--text-muted)] group-hover:text-[var(--accent-text)] transition-colors" />
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
