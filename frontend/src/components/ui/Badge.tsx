import * as React from "react";
import { cn } from "../../utils/cn";

type BadgeVariant = "neutral" | "accent" | "warning";

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
}

const badgeStyles: Record<BadgeVariant, string> = {
  neutral:
    "bg-[var(--bg-surface)] text-[var(--text-secondary)] border-[var(--border-subtle)]",
  accent:
    "bg-[var(--accent-soft)] text-[var(--accent-text)] border-[var(--accent-border)]",
  warning:
    "bg-[var(--warn-bg)] text-[var(--warn-text)] border-[var(--warn-border)]",
};

export function Badge({ className, variant = "neutral", ...props }: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 px-2 py-0.5 text-[11px] font-medium leading-4 rounded-md border whitespace-nowrap",
        badgeStyles[variant],
        className,
      )}
      {...props}
    />
  );
}
