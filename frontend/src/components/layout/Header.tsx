import { BookOpen, PanelLeft } from "lucide-react";
import type { ServiceHealth } from "../../types/chat";
import { cn } from "../../utils/cn";
import { Button } from "../ui/Button";

interface HeaderProps {
  title: string;
  health: ServiceHealth;
  sourceCount: number;
  sourcesOpen: boolean;
  onToggleSidebar: () => void;
  onToggleSources: () => void;
}

export function Header({
  title,
  health,
  sourceCount,
  sourcesOpen,
  onToggleSidebar,
  onToggleSources,
}: HeaderProps) {
  const statusLabel =
    health === "online" ? "Ready" : health === "offline" ? "Unavailable" : "Connecting";

  return (
    <header className="h-14 shrink-0 flex items-center justify-between gap-3 px-3 sm:px-4 border-b border-[var(--border-subtle)] bg-[var(--bg-canvas)]/90 backdrop-blur-xs">
      <div className="flex items-center gap-2 min-w-0">
        <Button
          size="icon"
          variant="ghost"
          onClick={onToggleSidebar}
          aria-label="Toggle sidebar"
        >
          <PanelLeft className="w-4 h-4" />
        </Button>
        <h1 className="text-[14px] font-medium text-[var(--text-primary)] truncate">
          {title}
        </h1>
      </div>

      <div className="flex items-center gap-2 shrink-0">
        <span
          className="inline-flex items-center gap-1.5 text-[12px] text-[var(--text-muted)] px-2"
          title={`Service status: ${statusLabel}`}
        >
          <span
            className={cn(
              "w-2 h-2 rounded-full",
              health === "online"
                ? "bg-emerald-500"
                : health === "offline"
                  ? "bg-amber-500"
                  : "bg-[var(--border-strong)] animate-pulse",
            )}
          />
          <span className="hidden sm:inline">{statusLabel}</span>
        </span>

        {sourceCount > 0 && (
          <Button
            size="sm"
            variant={sourcesOpen ? "primary" : "secondary"}
            onClick={onToggleSources}
            aria-pressed={sourcesOpen}
            aria-label="Toggle sources panel"
          >
            <BookOpen className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Sources</span>
            <span className="text-[11px] opacity-85 tabular-nums">{sourceCount}</span>
          </Button>
        )}
      </div>
    </header>
  );
}
