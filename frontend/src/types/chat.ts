export type SourceFormat = "pdf" | "txt" | "html" | "markdown";

export interface SourceCitation {
  /** Marker reference such as "S1" */
  sourceRef: string;
  /** Numeric badge label such as 1 */
  index: number;
  /** Clean human-readable document title */
  title: string;
  /** Original document identifier (doc_id) */
  docId: string;
  /** Friendly knowledge base name */
  knowledgeBase: string;
  sourceFormat: SourceFormat;
  page: number | null;
  sourcePages: number[];
  section: string | null;
  headings: string[];
  /** Backend-redacted passage preview */
  excerptPreview: string;
}

export type ErrorKind =
  | "timeout"
  | "rate_limit"
  | "provider"
  | "unavailable"
  | "input"
  | "auth"
  | "network";

export interface ChatError {
  kind: ErrorKind;
  title: string;
  message: string;
  retryable: boolean;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  createdAt: string;
  /** True once backend PII/secret redaction has run; only redacted messages persist locally. */
  redacted?: boolean;
  /** True when the backend determined sources lack sufficient evidence. */
  abstained?: boolean;
  /** True when the backend response was truncated before finishing. */
  truncated?: boolean;
  /** Verified citations attached to an assistant response. */
  citations?: SourceCitation[];
  /** User-safe warnings (never internal/debug strings). */
  warnings?: string[];
  /** Structured error state for failed requests (supports Retry). */
  error?: ChatError;
}

export interface Conversation {
  id: string;
  title: string;
  createdAt: string;
  updatedAt: string;
  messages: ChatMessage[];
}

export type ServiceHealth = "checking" | "online" | "offline";
