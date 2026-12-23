import type { SourceCitation, SourceFormat } from "../types/chat";

export interface BackendCitationItem {
  source_ref: string;
  rank: number;
  score: number;
  chunk_id: string;
  doc_id: string;
  evidence_id: string;
  source_format: SourceFormat;
  page?: number | null;
  source_pages?: number[];
  section?: string | null;
  passage_id?: string | null;
}

export interface BackendEvidenceItem {
  rank: number;
  score: number;
  chunk_id: string;
  doc_id: string;
  evidence_id: string;
  corpus_id: string;
  dataset_version: string;
  source_format: SourceFormat;
  page?: number | null;
  source_pages?: number[];
  section?: string | null;
  passage_id?: string | null;
  headings?: string[];
  retrieval_mode: string;
  excerpt_preview: string;
}

const CORPUS_LABELS: Record<string, string> = {
  nvidia_techqa_rag_eval_corpus: "IBM TechQA",
  ibm_watsonx_docs_qa_corpus: "IBM watsonx Docs",
  ibm_redbooks_pdfs: "IBM Redbooks",
};

export function friendlyKnowledgeBase(corpusId?: string): string {
  if (!corpusId) return "IBM Documentation";
  return CORPUS_LABELS[corpusId] ?? "IBM Documentation";
}

export function humanizeDocumentTitle(docId: string): string {
  const cleaned = docId
    .replace(/\.(pdf|txt|html|md|markdown)$/i, "")
    .replace(/[_]+/g, " ")
    .replace(/\s+PDF$/i, "")
    .replace(/\s+/g, " ")
    .trim();
  return cleaned || docId;
}

export function formatPageLabel(page: number | null, sourcePages: number[]): string | null {
  if (sourcePages && sourcePages.length > 1) {
    const sorted = [...new Set(sourcePages)].sort((a, b) => a - b);
    return `pp. ${sorted[0]}–${sorted[sorted.length - 1]}`;
  }
  if (page != null && Number.isFinite(page)) {
    return `p. ${page}`;
  }
  if (sourcePages && sourcePages.length === 1) {
    return `p. ${sourcePages[0]}`;
  }
  return null;
}

export function buildSourceCitations(
  rawCitations: BackendCitationItem[],
  suppliedEvidence: BackendEvidenceItem[],
  retrievedEvidence: BackendEvidenceItem[],
): SourceCitation[] {
  const evidenceByChunk = new Map<string, BackendEvidenceItem>();
  for (const item of retrievedEvidence) {
    evidenceByChunk.set(item.chunk_id, item);
  }
  for (const item of suppliedEvidence) {
    evidenceByChunk.set(item.chunk_id, item);
  }

  const seenRefs = new Set<string>();
  const citations: SourceCitation[] = [];

  for (const raw of rawCitations) {
    const ref = raw.source_ref.replace(/^\[|\]$/g, "").trim();
    if (!ref || seenRefs.has(ref)) continue;
    seenRefs.add(ref);
    const numMatch = ref.match(/(\d+)/);
    const index = numMatch ? Number.parseInt(numMatch[1], 10) : citations.length + 1;
    const ev = evidenceByChunk.get(raw.chunk_id);

    citations.push({
      sourceRef: ref,
      index,
      title: humanizeDocumentTitle(raw.doc_id),
      docId: raw.doc_id,
      knowledgeBase: friendlyKnowledgeBase(ev?.corpus_id),
      sourceFormat: raw.source_format,
      page: raw.page ?? ev?.page ?? null,
      sourcePages: raw.source_pages?.length ? raw.source_pages : (ev?.source_pages ?? []),
      section: raw.section ?? ev?.section ?? null,
      headings: ev?.headings ?? [],
      excerptPreview: ev?.excerpt_preview ?? "",
    });
  }

  return citations.sort((a, b) => a.index - b.index);
}

/**
 * Replace valid [S#] markers outside fenced/inline code with internal markdown
 * links (#cite-S#) so ReactMarkdown renders them safely as interactive chips.
 */
export function linkifyCitationMarkers(markdown: string, validRefs: Set<string>): string {
  if (!markdown || validRefs.size === 0) return markdown;

  // Split by fenced code blocks first so we never mutate code samples.
  const segments = markdown.split(/(```[\s\S]*?```)/g);
  return segments
    .map((seg, i) => {
      if (i % 2 === 1) return seg;
      // Split inline code spans within prose segments.
      const inlineParts = seg.split(/(`[^`\n]*`)/g);
      return inlineParts
        .map((part, j) => {
          if (j % 2 === 1) return part;
          return part
            // Prevent Markdown from turning backend ***REDACTED*** tokens into bold-italic text.
            .replace(/\*\*\*REDACTED\*\*\*/g, "`[REDACTED]`")
            .replace(/\[S(\d+)\]/g, (full, digits: string) => {
              const ref = `S${digits}`;
              return validRefs.has(ref) ? `[${ref}](#cite-${ref})` : full;
            });
        })
        .join("");
    })
    .join("");
}

/** Clean common "INSUFFICIENT_EVIDENCE:" prefix into user-friendly prose. */
export function cleanAbstentionText(text: string): string {
  return text.replace(/^\s*INSUFFICIENT_EVIDENCE\s*:\s*/i, "").trim();
}
