const SESSION_ID_KEY = "rag-session-id";
const CHAT_MESSAGES_KEY = "rag-chat-messages";

export interface StoredChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  citations?: import("@/api/types").Citation[];
}

function createId(): string {
  return crypto.randomUUID();
}

export function getSessionId(): string {
  let sessionId = sessionStorage.getItem(SESSION_ID_KEY);
  if (!sessionId) {
    sessionId = createId();
    sessionStorage.setItem(SESSION_ID_KEY, sessionId);
  }
  return sessionId;
}

export function resetSession(): string {
  sessionStorage.removeItem(CHAT_MESSAGES_KEY);
  const newId = createId();
  sessionStorage.setItem(SESSION_ID_KEY, newId);
  return newId;
}

export function loadMessages(): StoredChatMessage[] {
  const raw = sessionStorage.getItem(CHAT_MESSAGES_KEY);
  if (!raw) return [];
  try {
    return JSON.parse(raw) as StoredChatMessage[];
  } catch {
    return [];
  }
}

export function saveMessages(messages: StoredChatMessage[]): void {
  sessionStorage.setItem(CHAT_MESSAGES_KEY, JSON.stringify(messages));
}

export function createMessageId(): string {
  return createId();
}
