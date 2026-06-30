import { Loader2, RotateCcw, Send } from "lucide-react";
import { useEffect, useRef, useState, type KeyboardEvent } from "react";
import { toast } from "sonner";

import { useDocuments, useSendMessage } from "@/api/hooks";
import { ChatMessage } from "@/components/chat/ChatMessage";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Textarea } from "@/components/ui/textarea";
import {
  createMessageId,
  getSessionId,
  loadMessages,
  resetSession,
  saveMessages,
  type StoredChatMessage,
} from "@/lib/session";

const MAX_MESSAGE_LENGTH = 2000;

export function ChatPanel() {
  const [messages, setMessages] = useState<StoredChatMessage[]>(() => loadMessages());
  const [input, setInput] = useState("");
  const [sessionId, setSessionId] = useState(() => getSessionId());
  const bottomRef = useRef<HTMLDivElement>(null);
  const sendMessage = useSendMessage();
  const { data: documents = [] } = useDocuments();

  const indexedCount = documents.filter((doc) => doc.status === "indexed").length;

  useEffect(() => {
    saveMessages(messages);
  }, [messages]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sendMessage.isPending]);

  const handleNewSession = () => {
    const newId = resetSession();
    setSessionId(newId);
    setMessages([]);
    setInput("");
  };

  const handleSubmit = async () => {
    const trimmed = input.trim();
    if (!trimmed) {
      toast.error("Message cannot be empty");
      return;
    }
    if (trimmed.length > MAX_MESSAGE_LENGTH) {
      toast.error("Message exceeds maximum length");
      return;
    }

    const userMessage: StoredChatMessage = {
      id: createMessageId(),
      role: "user",
      content: trimmed,
    };
    setMessages((prev) => [...prev, userMessage]);
    setInput("");

    try {
      const response = await sendMessage.mutateAsync({
        session_id: sessionId,
        message: trimmed,
      });
      setSessionId(response.session_id);
      setMessages((prev) => [
        ...prev,
        {
          id: createMessageId(),
          role: "assistant",
          content: response.answer,
          citations: response.citations,
        },
      ]);
    } catch (error) {
      setMessages((prev) => prev.filter((message) => message.id !== userMessage.id));
      toast.error(error instanceof Error ? error.message : "Failed to send message");
    }
  };

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      if (!sendMessage.isPending) void handleSubmit();
    }
  };

  return (
    <Card className="flex h-[calc(100svh-10rem)] flex-col">
      <CardHeader className="flex flex-row items-start justify-between gap-4 border-b pb-4">
        <div>
          <CardTitle>Chat</CardTitle>
          <CardDescription>
            {indexedCount > 0
              ? `${indexedCount} indexed document${indexedCount === 1 ? "" : "s"} available for retrieval`
              : "No indexed documents — upload files on the Documents page first"}
          </CardDescription>
        </div>
        <Button variant="outline" size="sm" onClick={handleNewSession}>
          <RotateCcw className="size-3.5" />
          New session
        </Button>
      </CardHeader>
      <CardContent className="flex min-h-0 flex-1 flex-col gap-4 pt-4">
        <ScrollArea className="min-h-0 flex-1 pr-3">
          <div className="space-y-4 pb-2">
            {messages.length === 0 ? (
              <div className="rounded-lg border border-dashed py-16 text-center text-sm text-muted-foreground">
                Ask a question about your uploaded documents. Follow-up questions use this
                session&apos;s history (cleared when you close the tab or start a new session).
              </div>
            ) : (
              messages.map((message) => (
                <ChatMessage
                  key={message.id}
                  role={message.role}
                  content={message.content}
                  citations={message.citations}
                />
              ))
            )}
            {sendMessage.isPending && (
              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Loader2 className="size-4 animate-spin" />
                Retrieving context and generating answer…
              </div>
            )}
            <div ref={bottomRef} />
          </div>
        </ScrollArea>
        <div className="space-y-2">
          <Textarea
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question about your documents…"
            rows={3}
            maxLength={MAX_MESSAGE_LENGTH}
            disabled={sendMessage.isPending}
          />
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs text-muted-foreground">
              {input.length}/{MAX_MESSAGE_LENGTH}
            </span>
            <Button type="button" onClick={() => void handleSubmit()} disabled={sendMessage.isPending}>
              {sendMessage.isPending ? (
                <Loader2 className="size-4 animate-spin" />
              ) : (
                <Send className="size-4" />
              )}
              Send
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
