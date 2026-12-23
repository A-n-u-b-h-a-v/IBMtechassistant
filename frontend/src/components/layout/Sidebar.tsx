import { useState } from "react";
import {
  Check,
  Layers,
  MessageSquare,
  Moon,
  Pencil,
  Plus,
  Search,
  Sun,
  Trash2,
  X,
} from "lucide-react";
import type { Conversation } from "../../types/chat";
import { cn } from "../../utils/cn";
import { Button } from "../ui/Button";

interface SidebarProps {
  open: boolean;
  conversations: Conversation[];
  activeId: string | null;
  theme: "light" | "dark";
  onToggleTheme: () => void;
  onNewChat: () => void;
  onSelect: (id: string) => void;
  onRename: (id: string, title: string) => void;
  onDelete: (id: string) => void;
  onCloseMobile: () => void;
}

export function Sidebar({
  open,
  conversations,
  activeId,
  theme,
  onToggleTheme,
  onNewChat,
  onSelect,
  onRename,
  onDelete,
  onCloseMobile,
}: SidebarProps) {
  const [filter, setFilter] = useState("");
  const [editingId, setEditingId] = useState<string | null>(null);
  const [draftTitle, setDraftTitle] = useState("");

  const filtered = filter.trim()
    ? conversations.filter((c) => c.title.toLowerCase().includes(filter.trim().toLowerCase()))
    : conversations;

  const startRename = (conv: Conversation) => {
    setEditingId(conv.id);
    setDraftTitle(conv.title);
  };

  const commitRename = () => {
    if (editingId && draftTitle.trim()) {
      onRename(editingId, draftTitle);
    }
    setEditingId(null);
  };

  return (
    <>
      {/* Mobile backdrop */}
      {open && (
        <div
          className="fixed inset-0 z-30 bg-black/30 md:hidden"
          aria-hidden="true"
          onClick={onCloseMobile}
        />
      )}

      <aside
        aria-label="Conversation history"
        className={cn(
          "fixed left-0 top-0 bottom-0 z-40 w-[268px] flex flex-col border-r border-[var(--border-subtle)] bg-[var(--bg-surface)] transition-transform duration-200 ease-out",
          "md:static md:z-0 md:transition-[width,opacity] md:duration-200",
          open
            ? "translate-x-0 md:w-[264px] md:opacity-100"
            : "-translate-x-full md:w-0 md:overflow-hidden md:border-r-0 md:opacity-0",
        )}
      >
        {/* Brand header */}
        <div className="flex items-center justify-between px-3.5 h-14 border-b border-[var(--border-subtle)] shrink-0">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-7 h-7 rounded-lg bg-[var(--accent)] text-white flex items-center justify-center shrink-0">
              <Layers className="w-4 h-4" />
            </div>
            <span className="text-[14px] font-semibold tracking-tight text-[var(--text-primary)] truncate">
              TechAssist AI
            </span>
          </div>
          <Button
            size="icon"
            variant="ghost"
            className="md:hidden"
            onClick={onCloseMobile}
            aria-label="Close sidebar"
          >
            <X className="w-4 h-4" />
          </Button>
        </div>

        {/* New chat + search */}
        <div className="p-3 space-y-2 shrink-0">
          <Button
            variant="secondary"
            className="w-full justify-start"
            onClick={() => {
              onNewChat();
              onCloseMobile();
            }}
          >
            <Plus className="w-4 h-4" />
            <span>New chat</span>
          </Button>

          {conversations.length > 0 && (
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-[var(--text-muted)] absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="search"
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                placeholder="Search chats…"
                aria-label="Search conversations"
                className="w-full h-8 pl-8 pr-2.5 text-xs rounded-lg border border-[var(--border-subtle)] bg-[var(--bg-elevated)] text-[var(--text-primary)] placeholder:text-[var(--text-muted)] focus:outline-none focus:border-[var(--accent)]"
              />
            </div>
          )}
        </div>

        {/* Conversation list */}
        <nav className="flex-1 overflow-y-auto px-2 pb-3 space-y-0.5">
          {filtered.length === 0 ? (
            <p className="text-xs text-[var(--text-muted)] px-3 py-6 text-center">
              {conversations.length === 0 ? "No conversations yet." : "No matching chats."}
            </p>
          ) : (
            filtered.map((conv) => {
              const isActive = conv.id === activeId;
              const isEditing = editingId === conv.id;

              if (isEditing) {
                return (
                  <div
                    key={conv.id}
                    className="flex items-center gap-1 px-2 py-1.5 rounded-lg bg-[var(--bg-active)]"
                  >
                    <input
                      autoFocus
                      value={draftTitle}
                      maxLength={80}
                      onChange={(e) => setDraftTitle(e.target.value)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter") commitRename();
                        if (e.key === "Escape") setEditingId(null);
                      }}
                      aria-label="Rename conversation"
                      className="flex-1 min-w-0 text-xs px-1.5 py-1 rounded bg-[var(--bg-elevated)] border border-[var(--accent)] text-[var(--text-primary)] focus:outline-none"
                    />
                    <Button size="icon" variant="ghost" className="h-6 w-6" onClick={commitRename} aria-label="Save name">
                      <Check className="w-3.5 h-3.5" />
                    </Button>
                    <Button size="icon" variant="ghost" className="h-6 w-6" onClick={() => setEditingId(null)} aria-label="Cancel rename">
                      <X className="w-3.5 h-3.5" />
                    </Button>
                  </div>
                );
              }

              return (
                <div
                  key={conv.id}
                  className={cn(
                    "group flex items-center gap-1.5 px-2.5 py-2 rounded-lg transition-colors",
                    isActive
                      ? "bg-[var(--bg-active)] text-[var(--text-primary)]"
                      : "text-[var(--text-secondary)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)]",
                  )}
                >
                  <button
                    type="button"
                    onClick={() => {
                      onSelect(conv.id);
                      onCloseMobile();
                    }}
                    className="flex items-center gap-2 flex-1 min-w-0 text-left cursor-pointer focus-visible:outline-none"
                  >
                    <MessageSquare className="w-3.5 h-3.5 shrink-0 opacity-70" />
                    <span className="text-[13px] truncate">{conv.title}</span>
                  </button>
                  <div className="flex items-center gap-0.5 opacity-0 group-hover:opacity-100 focus-within:opacity-100 transition-opacity shrink-0">
                    <button
                      type="button"
                      onClick={() => startRename(conv)}
                      aria-label={`Rename ${conv.title}`}
                      className="p-1 rounded hover:bg-[var(--bg-elevated)] text-[var(--text-muted)] hover:text-[var(--text-primary)] cursor-pointer"
                    >
                      <Pencil className="w-3 h-3" />
                    </button>
                    <button
                      type="button"
                      onClick={() => onDelete(conv.id)}
                      aria-label={`Delete ${conv.title}`}
                      className="p-1 rounded hover:bg-red-50 dark:hover:bg-red-950/60 text-[var(--text-muted)] hover:text-red-600 dark:hover:text-red-400 cursor-pointer"
                    >
                      <Trash2 className="w-3 h-3" />
                    </button>
                  </div>
                </div>
              );
            })
          )}
        </nav>

        {/* Footer: knowledge scope indicator + theme toggle */}
        <div className="p-3 border-t border-[var(--border-subtle)] flex items-center justify-between gap-2 shrink-0">
          <div className="min-w-0">
            <p className="text-[11.5px] font-medium text-[var(--text-secondary)] truncate">
              Unified IBM Knowledge
            </p>
            <p className="text-[10.5px] text-[var(--text-muted)] truncate">
              TechQA · watsonx · Redbooks
            </p>
          </div>
          <Button
            size="icon"
            variant="ghost"
            onClick={onToggleTheme}
            aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
            title={theme === "dark" ? "Light mode" : "Dark mode"}
          >
            {theme === "dark" ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </Button>
        </div>
      </aside>
    </>
  );
}
