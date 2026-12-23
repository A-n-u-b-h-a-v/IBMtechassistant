import { useCallback, useEffect, useRef, useState } from "react";
import { ChatMessage } from "../components/chat/ChatMessage";
import { Composer } from "../components/chat/Composer";
import { EmptyState } from "../components/chat/EmptyState";
import { LoadingMessage } from "../components/chat/LoadingMessage";
import { SourcePanel } from "../components/citations/SourcePanel";
import { Header } from "../components/layout/Header";
import { Sidebar } from "../components/layout/Sidebar";
import { useConversations } from "../hooks/useConversations";
import { useTheme } from "../hooks/useTheme";
import { checkServiceHealth } from "../services/api";
import type { ServiceHealth, SourceCitation } from "../types/chat";

export function ChatPage() {
  const { theme, toggleTheme } = useTheme();
  const {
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
  } = useConversations();

  const [sidebarOpen, setSidebarOpen] = useState(() =>
    typeof window !== "undefined" ? window.innerWidth >= 768 : true,
  );
  const [health, setHealth] = useState<ServiceHealth>("checking");
  const [sourcesOpen, setSourcesOpen] = useState(false);
  const [panelCitations, setPanelCitations] = useState<SourceCitation[]>([]);
  const [selectedSourceRef, setSelectedSourceRef] = useState<string | null>(null);

  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const controller = new AbortController();
    void checkServiceHealth(controller.signal).then(setHealth);
    const id = window.setInterval(() => {
      void checkServiceHealth().then(setHealth);
    }, 60_000);
    return () => {
      controller.abort();
      window.clearInterval(id);
    };
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [activeConversation?.messages.length, isLoading]);

  // Keep right-side panel citations synced when switching conversations.
  useEffect(() => {
    setSourcesOpen(false);
    setSelectedSourceRef(null);
    const msgs = activeConversation?.messages ?? [];
    const lastWithCites = [...msgs].reverse().find((m) => (m.citations?.length ?? 0) > 0);
    setPanelCitations(lastWithCites?.citations ?? []);
  }, [activeId]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleSend = useCallback(
    async (question: string) => {
      const assistantMsg = await sendQuestion(question);
      if (assistantMsg?.citations && assistantMsg.citations.length > 0) {
        setPanelCitations(assistantMsg.citations);
      }
    },
    [sendQuestion],
  );

  const handleRetry = useCallback(
    async (errorMessageId: string) => {
      const msgs = activeConversation?.messages ?? [];
      const errIdx = msgs.findIndex((m) => m.id === errorMessageId);
      const prevUser = errIdx > 0 ? msgs[errIdx - 1] : undefined;
      if (!prevUser || prevUser.role !== "user") return;
      const assistantMsg = await sendQuestion(prevUser.content, {
        retryTargetMessageId: errorMessageId,
      });
      if (assistantMsg?.citations && assistantMsg.citations.length > 0) {
        setPanelCitations(assistantMsg.citations);
      }
    },
    [activeConversation?.messages, sendQuestion],
  );

  const handleSelectCitation = useCallback(
    (citation: SourceCitation, messageCitations: SourceCitation[]) => {
      setPanelCitations(messageCitations);
      setSelectedSourceRef(citation.sourceRef);
      setSourcesOpen(true);
    },
    [],
  );

  const handleOpenSources = useCallback((messageCitations: SourceCitation[]) => {
    setPanelCitations(messageCitations);
    setSelectedSourceRef((prev) =>
      prev && messageCitations.some((c) => c.sourceRef === prev)
        ? prev
        : (messageCitations[0]?.sourceRef ?? null),
    );
    setSourcesOpen(true);
  }, []);

  const hasMessages = (activeConversation?.messages.length ?? 0) > 0;

  return (
    <div className="flex h-dvh w-full overflow-hidden bg-[var(--bg-canvas)] text-[var(--text-primary)]">
      <Sidebar
        open={sidebarOpen}
        conversations={conversations}
        activeId={activeId}
        theme={theme}
        onToggleTheme={toggleTheme}
        onNewChat={() => {
          startNewChat();
          setSourcesOpen(false);
          setPanelCitations([]);
          setSelectedSourceRef(null);
        }}
        onSelect={selectConversation}
        onRename={renameConversation}
        onDelete={deleteConversation}
        onCloseMobile={() => {
          if (window.innerWidth < 768) setSidebarOpen(false);
        }}
      />

      <main className="flex-1 flex flex-col min-w-0 h-full">
        <Header
          title={activeConversation?.title ?? "New conversation"}
          health={health}
          sourceCount={panelCitations.length}
          sourcesOpen={sourcesOpen}
          onToggleSidebar={() => setSidebarOpen((v) => !v)}
          onToggleSources={() => setSourcesOpen((v) => !v)}
        />

        {!hasMessages ? (
          <EmptyState
            isLoading={isLoading}
            onSend={(q) => void handleSend(q)}
            onCancel={cancelRequest}
          />
        ) : (
          <>
            <div className="flex-1 overflow-y-auto px-4 sm:px-6">
              <div className="max-w-3xl mx-auto pb-6 divide-y divide-[var(--border-subtle)]/50">
                {activeConversation?.messages.map((msg) => (
                  <ChatMessage
                    key={msg.id}
                    message={msg}
                    selectedSourceRef={selectedSourceRef}
                    onSelectCitation={handleSelectCitation}
                    onOpenSources={handleOpenSources}
                    onRetry={(id) => void handleRetry(id)}
                  />
                ))}
                {isLoading && <LoadingMessage onCancel={cancelRequest} />}
                <div ref={bottomRef} />
              </div>
            </div>

            <div className="shrink-0 border-t border-[var(--border-subtle)] bg-[var(--bg-canvas)] px-4 sm:px-6 py-3.5">
              <Composer
                isLoading={isLoading}
                onSend={(q) => void handleSend(q)}
                onCancel={cancelRequest}
              />
            </div>
          </>
        )}
      </main>

      <SourcePanel
        open={sourcesOpen}
        citations={panelCitations}
        selectedRef={selectedSourceRef}
        onSelectRef={setSelectedSourceRef}
        onClose={() => setSourcesOpen(false)}
      />
    </div>
  );
}
