# Code Summary — frontend

## Overview

React + Vite + TypeScript UI for document management and RAG chat (US-001–US-008).

## Stack

- React 19, Vite, TypeScript
- shadcn/ui + Tailwind CSS v4
- React Router, TanStack React Query
- Sonner toasts

## Structure

```text
frontend/src/
  api/           # HTTP client + React Query hooks
  components/
    chat/        # ChatPanel, ChatMessage, CitationList
    documents/   # Upload, list, status badges
    layout/      # App shell + navigation
    ui/          # shadcn components
  lib/           # session (sessionStorage), format helpers
  pages/         # DocumentsPage, ChatPage
```

## Features

| Story | UI |
|-------|-----|
| US-001 | File upload with sync processing feedback |
| US-002 | Document table with metadata + empty state |
| US-003 | Delete with confirmation dialog |
| US-004 | Re-index action with status polling |
| US-005 | Chat input + assistant responses |
| US-006 | Session history in sessionStorage (follow-ups) |
| US-007 | New session button; history in sessionStorage (clears on tab close) |
| US-008 | Citations with similarity scores as percentages |

## Dev

```bash
cd frontend
npm install
npm run dev
```

Vite proxies `/api` → `http://127.0.0.1:8000`. Start the backend first.

## Build

```bash
npm run build
npm run preview
```

---
