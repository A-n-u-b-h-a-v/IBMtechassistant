import { useCallback, useEffect, useRef, useState } from "react";
import { ApiRequestError, askQuestion } from "../services/api";
import type { ChatMessage, Conversation } from "../types/chat";
import { loadConversations, makeConversationTitle, saveConversations } from "../utils/storage";

function newId(): string {
  return typeof crypto !== "undefined" && crypto.randomUUID
    ? crypto.randomUUID()
    : `${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

export function useConversations() {
  const [conversations, setConversations] = useState<Conversation[]>(() => loadConversations());
  const [activeId, setActiveId] = useState<string | null>(() => {
    const loaded = loadConversations();
    return loaded[0]?.id ?? null;
  });
  const [isLoading, setIsLoading] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    saveConversations(conversations);
  }, [conversations]);

  const activeConversation = conversations.find((c) => c.id === activeId) ?? null;

  const startNewChat = useCallback(() => {
    abortRef.current?.abort();
    setIsLoading(false);
    setActiveId(null);
  }, []);

  const selectConversation = useCallback((id: string) => {
    setActiveId(id);
  }, []);

  const renameConversation = useCallback((id: string, title: string) => {
    const trimmed = title.trim();
    if (!trimmed) return;
    setConversations((prev) =>
      prev.map((c) =>
        c.id === id ? { ...c, title: trimmed.slice(0, 80), updatedAt: new Date().toISOString() } : c,
      ),
    );
  }, []);

  const deleteConversation = useCallback(
    (id: string) => {
      if (id === activeId) {
        abortRef.current?.abort();
        setIsLoading(false);
        setActiveId(null);
      }
      setConversations((prev) => prev.filter((c) => c.id !== id));
    },
    [activeId],
  );

  const cancelRequest = useCallback(() => {
    abortRef.current?.abort();
    abortRef.current = null;
    setIsLoading(false);
  }, []);

  const sendQuestion = useCallback(
    async (rawQuestion: string, options?: { retryTargetMessageId?: string }) => {
      const trimmed = rawQuestion.trim();
      if (!trimmed || isLoading) return null;

      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      const now = new Date().toISOString();
      let targetConvId = activeId;
      let userMsgId = newId();

      if (!targetConvId || !conversations.some((c) => c.id === targetConvId)) {
        const created: Conversation = {
          id: newId(),
          title: makeConversationTitle(trimmed),
          createdAt: now,
          updatedAt: now,
          messages: [{ id: userMsgId, role: "user", content: trimmed, createdAt: now }],
        };
        targetConvId = created.id;
        setConversations((prev) => [created, ...prev]);
        setActiveId(created.id);
      } else if (options?.retryTargetMessageId) {
        const conv = conversations.find((c) => c.id === targetConvId);
        const errIdx = conv?.messages.findIndex((m) => m.id === options.retryTargetMessageId) ?? -1;
        const prevUser = errIdx > 0 ? conv?.messages[errIdx - 1] : undefined;
        if (prevUser?.role === "user") userMsgId = prevUser.id;
        setConversations((prev) =>
          prev.map((c) =>
            c.id === targetConvId
              ? {
                  ...c,
                  updatedAt: now,
                  messages: c.messages.filter((m) => m.id !== options.retryTargetMessageId),
                }
              : c,
          ),
        );
      } else {
        const userMsg: ChatMessage = {
          id: userMsgId,
          role: "user",
          content: trimmed,
          createdAt: now,
        };
        setConversations((prev) =>
          prev.map((c) =>
            c.id === targetConvId
              ? { ...c, updatedAt: now, messages: [...c.messages, userMsg] }
              : c,
          ),
        );
      }

      const convId = targetConvId;
      setIsLoading(true);

      try {
        const res = await askQuestion(trimmed, { signal: controller.signal });
        const assistantMsg: ChatMessage = {
          id: newId(),
          role: "assistant",
          content: res.answer,
          createdAt: new Date().toISOString(),
          redacted: true,
          abstained: res.abstained,
          truncated: res.truncated,
          citations: res.citations,
          warnings: res.warnings,
        };

        setConversations((prev) =>
          prev.map((c) => {
            if (c.id !== convId) return c;
            const isFirst = c.messages.length === 1;
            return {
              ...c,
              title: isFirst ? makeConversationTitle(res.redactedQuery) : c.title,
              updatedAt: assistantMsg.createdAt,
              messages: [
                ...c.messages.map((m) =>
                  m.id === userMsgId ? { ...m, content: res.redactedQuery, redacted: true } : m,
                ),
                assistantMsg,
              ],
            };
          }),
        );
        return assistantMsg;
      } catch (err) {
        if (err instanceof DOMException && err.name === "AbortError") {
          return null;
        }
        const chatError =
          err instanceof ApiRequestError
            ? err.chatError
            : {
                kind: "network" as const,
                title: "Connection error",
                message: "Unable to complete your request. Please try again.",
                retryable: true,
              };
        const errMsg: ChatMessage = {
          id: newId(),
          role: "assistant",
          content: "",
          createdAt: new Date().toISOString(),
          error: chatError,
        };
        setConversations((prev) =>
          prev.map((c) =>
            c.id === convId
              ? { ...c, updatedAt: errMsg.createdAt, messages: [...c.messages, errMsg] }
              : c,
          ),
        );
        return null;
      } finally {
        if (abortRef.current === controller) {
          abortRef.current = null;
          setIsLoading(false);
        }
      }
    },
    [activeId, conversations, isLoading],
  );

  return {
    conversations,
    activeConversation,
    activeId,
    isLoading,
    startNewChat,
    selectConversation,
    renameConversation,
    deleteConversation,
    sendQuestion,
    cancelRequest,
  };
}
