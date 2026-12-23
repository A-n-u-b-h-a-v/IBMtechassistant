import type { Conversation } from "../types/chat";

const STORAGE_KEY = "techassist.conversations.v1";
const THEME_KEY = "techassist.theme.v1";
const MAX_CONVERSATIONS = 50;

export function loadConversations(): Conversation[] {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed
      .filter(
        (c): c is Conversation =>
          c &&
          typeof c.id === "string" &&
          typeof c.title === "string" &&
          Array.isArray(c.messages),
      )
      .slice(0, MAX_CONVERSATIONS);
  } catch {
    return [];
  }
}

/**
 * Only persist backend-redacted messages and clean error states.
 * Never store raw unredacted user text in browser storage.
 */
export function saveConversations(conversations: Conversation[]): void {
  try {
    const sanitized: Conversation[] = conversations
      .slice(0, MAX_CONVERSATIONS)
      // Never persist conversations that lack a backend-redacted user turn (protects raw titles too).
      .filter((conv) => conv.messages.some((m) => m.role === "user" && m.redacted === true))
      .map((conv) => ({
        ...conv,
        messages: conv.messages.filter((m) => m.role === "assistant" || m.redacted === true),
      }));
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(sanitized));
  } catch {
    // Ignore storage quota or private-browsing errors cleanly.
  }
}

export function loadTheme(): "light" | "dark" {
  try {
    const saved = window.localStorage.getItem(THEME_KEY);
    if (saved === "light" || saved === "dark") return saved;
  } catch {
    // ignore
  }
  return window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

export function saveTheme(theme: "light" | "dark"): void {
  try {
    window.localStorage.setItem(THEME_KEY, theme);
  } catch {
    // ignore
  }
}

export function makeConversationTitle(question: string): string {
  const compact = question.replace(/\s+/g, " ").trim();
  if (compact.length <= 54) return compact;
  return `${compact.slice(0, 51).trimEnd()}…`;
}
