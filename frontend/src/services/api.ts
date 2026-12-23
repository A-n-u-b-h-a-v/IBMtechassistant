import type { ChatError, ServiceHealth, SourceCitation } from "../types/chat";
import {
  buildSourceCitations,
  type BackendCitationItem,
  type BackendEvidenceItem,
} from "../utils/citations";

const API_BASE = "/api";
const REQUEST_TIMEOUT_MS = 120_000;

interface BackendAskResponse {
  status: "ok" | "truncated";
  answer_complete: boolean;
  completion_status: "complete" | "truncated";
  query: string;
  answer: string;
  abstained: boolean;
  citations?: BackendCitationItem[];
  invalid_citation_refs?: string[];
  retrieved_evidence?: BackendEvidenceItem[];
  supplied_evidence?: BackendEvidenceItem[];
  warnings?: string[];
}

interface BackendErrorResponse {
  error_code?: string;
  message?: string;
  retryable?: boolean;
}

export interface AskResult {
  /** Backend-redacted copy of the user query (safe for local storage). */
  redactedQuery: string;
  answer: string;
  abstained: boolean;
  truncated: boolean;
  citations: SourceCitation[];
  warnings: string[];
}

export class ApiRequestError extends Error {
  readonly chatError: ChatError;

  constructor(chatError: ChatError) {
    super(chatError.message);
    this.name = "ApiRequestError";
    this.chatError = chatError;
  }
}

function mapErrorResponse(status: number, body: BackendErrorResponse | null): ChatError {
  const code = body?.error_code ?? "";
  const retryable = Boolean(body?.retryable);

  if (status === 401 || status === 403) {
    return {
      kind: "auth",
      title: "Access restricted",
      message: "The assistant could not authorize this request. Please contact your administrator.",
      retryable: false,
    };
  }
  if (status === 504 || code === "provider_timeout") {
    return {
      kind: "timeout",
      title: "Request timed out",
      message: "The answer service took too long to respond. Please try again.",
      retryable: true,
    };
  }
  if (status === 429 || code === "rate_limit_exhausted" || code === "api_rate_limit_exceeded") {
    return {
      kind: "rate_limit",
      title: "Rate limit reached",
      message:
        code === "cost_budget_exceeded"
          ? "Daily usage capacity has been reached. Please try again later."
          : "Too many requests right now. Please wait a moment and retry.",
      retryable: code !== "cost_budget_exceeded",
    };
  }
  if (code === "prompt_injection_blocked") {
    return {
      kind: "input",
      title: "Request blocked",
      message: "Please rephrase your question as a standard technical support inquiry.",
      retryable: false,
    };
  }
  if (status === 400 || status === 413 || status === 422 || code === "query_token_limit") {
    return {
      kind: "input",
      title: "Unable to process question",
      message:
        code === "query_token_limit"
          ? "Your question is too long. Please shorten it and try again."
          : "Please enter a valid technical question between 3 and 2,000 characters.",
      retryable: false,
    };
  }
  if (status === 503 || code === "qdrant_unavailable" || code === "collection_not_found") {
    return {
      kind: "unavailable",
      title: "Knowledge base unavailable",
      message: "The technical knowledge base is temporarily unavailable. Please try again shortly.",
      retryable: true,
    };
  }
  return {
    kind: "provider",
    title: "Service error",
    message: "Could not generate an answer right now. Please try again.",
    retryable: retryable || status >= 500,
  };
}

/**
 * Filter warnings down to end-user-relevant messages (hide internal debug/citation jargon).
 */
function sanitizeUserWarnings(rawWarnings: string[] | undefined, truncated: boolean): string[] {
  const out: string[] = [];
  if (truncated) {
    out.push("This response reached the maximum length and may be incomplete.");
  }
  if (rawWarnings?.some((w) => /prompt-injection/i.test(w))) {
    out.push("A potentially unsafe instruction in the input or source text was safely ignored.");
  }
  return out;
}

export async function checkServiceHealth(signal?: AbortSignal): Promise<ServiceHealth> {
  try {
    const res = await fetch(`${API_BASE}/health`, {
      method: "GET",
      signal,
      cache: "no-store",
    });
    if (!res.ok) return "offline";
    const data = (await res.json()) as { status?: string };
    return data.status === "ok" ? "online" : "offline";
  } catch {
    return "offline";
  }
}

export async function askQuestion(
  question: string,
  options?: { signal?: AbortSignal },
): Promise<AskResult> {
  const controller = new AbortController();
  let timedOut = false;

  const timer = window.setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, REQUEST_TIMEOUT_MS);

  const onExternalAbort = () => controller.abort();
  options?.signal?.addEventListener("abort", onExternalAbort, { once: true });

  try {
    // Only send the user question; backend enforces unified search across all 3 IBM corpora.
    const res = await fetch(`${API_BASE}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
      signal: controller.signal,
    });

    if (!res.ok) {
      let body: BackendErrorResponse | null = null;
      try {
        body = (await res.json()) as BackendErrorResponse;
      } catch {
        body = null;
      }
      throw new ApiRequestError(mapErrorResponse(res.status, body));
    }

    const data = (await res.json()) as BackendAskResponse;
    const truncated = data.status === "truncated" || !data.answer_complete;
    const citations = buildSourceCitations(
      data.citations ?? [],
      data.supplied_evidence ?? [],
      data.retrieved_evidence ?? [],
    );

    return {
      redactedQuery: data.query || question,
      answer: data.answer,
      abstained: Boolean(data.abstained),
      truncated,
      citations,
      warnings: sanitizeUserWarnings(data.warnings, truncated),
    };
  } catch (err) {
    if (err instanceof ApiRequestError) throw err;
    if (timedOut) {
      throw new ApiRequestError({
        kind: "timeout",
        title: "Request timed out",
        message: "The answer service took too long to respond. Please try again.",
        retryable: true,
      });
    }
    if (err instanceof DOMException && err.name === "AbortError") {
      throw err;
    }
    throw new ApiRequestError({
      kind: "network",
      title: "Connection error",
      message: "Unable to reach TechAssist AI. Verify the service is running and try again.",
      retryable: true,
    });
  } finally {
    window.clearTimeout(timer);
    options?.signal?.removeEventListener("abort", onExternalAbort);
  }
}
