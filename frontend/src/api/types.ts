export type ProcessingStatus = "pending" | "processing" | "indexed" | "failed";

export interface Document {
  id: string;
  filename: string;
  mime_type: string;
  file_size_bytes: number;
  page_count: number | null;
  chunk_count: number;
  status: ProcessingStatus;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface DocumentListResponse {
  documents: Document[];
}

export interface Citation {
  document_id: string;
  document_name: string;
  chunk_index: number;
  page_number: number | null;
  section_title: string | null;
  excerpt: string;
  similarity_score: number;
}

export interface ChatRequest {
  session_id: string;
  message: string;
}

export interface ChatResponse {
  session_id: string;
  answer: string;
  citations: Citation[];
  retrieval_performed: boolean;
}

export interface ApiError {
  detail: string | { msg: string }[];
}
