import * as React from "react";
import ReactMarkdown from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import rehypeSanitize, { defaultSchema } from "rehype-sanitize";
import remarkGfm from "remark-gfm";
import type { SourceCitation } from "../../types/chat";
import { linkifyCitationMarkers } from "../../utils/citations";
import { CitationChip } from "../citations/CitationChip";
import { CodeBlock } from "./CodeBlock";

interface MarkdownRendererProps {
  content: string;
  citations?: SourceCitation[];
  selectedSourceRef?: string | null;
  onSelectCitation?: (citation: SourceCitation) => void;
}

const SAFE_URL_PROTOCOLS = new Set(["http:", "https:"]);

function isSafeExternalUrl(href: string | undefined): boolean {
  if (!href) return false;
  try {
    const parsed = new URL(href, window.location.origin);
    return SAFE_URL_PROTOCOLS.has(parsed.protocol);
  } catch {
    return false;
  }
}

function extractText(node: React.ReactNode): string {
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(extractText).join("");
  if (React.isValidElement<{ children?: React.ReactNode }>(node)) {
    return extractText(node.props.children);
  }
  return "";
}

const sanitizeSchema = {
  ...defaultSchema,
  attributes: {
    ...defaultSchema.attributes,
    a: ["href", "title"],
    code: ["className"],
  },
  protocols: {
    href: ["http", "https", "#"],
  },
};

export function MarkdownRenderer({
  content,
  citations = [],
  selectedSourceRef,
  onSelectCitation,
}: MarkdownRendererProps) {
  const citationMap = new Map<string, SourceCitation>();
  for (const c of citations) {
    citationMap.set(c.sourceRef, c);
  }

  const processed = linkifyCitationMarkers(content, new Set(citationMap.keys()));

  return (
    <div className="prose-tech">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        // Sanitize strictly before highlighting so untrusted HTML from model output can never render.
        rehypePlugins={[
          [rehypeSanitize, sanitizeSchema],
          [rehypeHighlight, { detect: true, ignoreMissing: true }],
        ]}
        components={{
          a({ href, children }) {
            if (href?.startsWith("#cite-")) {
              const ref = href.slice("#cite-".length);
              const cite = citationMap.get(ref);
              if (cite && onSelectCitation) {
                return (
                  <CitationChip
                    citation={cite}
                    active={selectedSourceRef === cite.sourceRef}
                    onSelect={onSelectCitation}
                  />
                );
              }
              return <span>[{children}]</span>;
            }
            if (!isSafeExternalUrl(href)) {
              return <span>{children}</span>;
            }
            return (
              <a href={href} target="_blank" rel="noopener noreferrer">
                {children}
              </a>
            );
          },
          pre({ children }) {
            const child = React.Children.toArray(children)[0];
            let language: string | undefined;
            if (React.isValidElement<{ className?: string }>(child)) {
              const match = /language-([\w-]+)/.exec(child.props.className ?? "");
              if (match) language = match[1];
            }
            const rawCode = extractText(children).replace(/\n$/, "");
            return (
              <CodeBlock language={language} rawCode={rawCode}>
                {children}
              </CodeBlock>
            );
          },
          table({ children }) {
            return (
              <div className="overflow-x-auto my-3 rounded-lg border border-[var(--border-subtle)]">
                <table className="!my-0 !border-0">{children}</table>
              </div>
            );
          },
        }}
      >
        {processed}
      </ReactMarkdown>
    </div>
  );
}
