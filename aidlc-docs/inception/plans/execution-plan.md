# Execution Plan

## Detailed Analysis Summary

### Project Context
- **Project Type**: Greenfield
- **Request**: AI-Powered Technical Knowledge Assistant (RAG learning project)
- **Constraint**: All technologies free (Pinecone Starter, Gemini Free Tier, local embeddings)
- **MVP Scope**: Document upload/index, chat Q&A with citations, manual RAG pipeline — admin/evaluation deferred

### Change Impact Assessment
- **User-facing changes**: Yes — new React UI with document management and chat
- **Structural changes**: Yes — greenfield multi-component architecture (frontend + backend modules)
- **Data model changes**: Yes — SQLite document metadata schema; Pinecone vector index
- **API changes**: Yes — new FastAPI REST endpoints for documents and chat
- **NFR impact**: Yes — free-tier limits, local deployment, sync processing, API key handling

### Risk Assessment
- **Risk Level**: Medium
- **Rollback Complexity**: Easy (greenfield, no production deployment)
- **Testing Complexity**: Moderate — integration across Pinecone, Gemini, Tesseract, and manual RAG pipeline
- **Key Unknowns**: Pinecone Starter free-tier limits at scale; Gemini free-tier rate limits; OCR quality on scanned PDFs

---

## Workflow Visualization

```mermaid
flowchart TD
    Start(["User Request"])

    subgraph INCEPTION["INCEPTION PHASE"]
        WD["Workspace Detection<br/>COMPLETED"]
        RE["Reverse Engineering<br/>SKIPPED"]
        RA["Requirements Analysis<br/>COMPLETED"]
        US["User Stories<br/>COMPLETED"]
        WP["Workflow Planning<br/>COMPLETED"]
        AD["Application Design<br/>EXECUTE"]
        UG["Units Generation<br/>EXECUTE"]
    end

    subgraph CONSTRUCTION["CONSTRUCTION PHASE"]
        subgraph U1["Unit 1: backend-ingestion"]
            FD1["Functional Design<br/>EXECUTE"]
            NFRA1["NFR Requirements<br/>EXECUTE"]
            NFRD1["NFR Design<br/>EXECUTE"]
            ID1["Infrastructure Design<br/>SKIP"]
            CG1["Code Generation<br/>EXECUTE"]
        end
        subgraph U2["Unit 2: backend-rag"]
            FD2["Functional Design<br/>EXECUTE"]
            NFRA2["NFR Requirements<br/>EXECUTE"]
            NFRD2["NFR Design<br/>EXECUTE"]
            ID2["Infrastructure Design<br/>SKIP"]
            CG2["Code Generation<br/>EXECUTE"]
        end
        subgraph U3["Unit 3: frontend"]
            FD3["Functional Design<br/>SKIP"]
            NFRA3["NFR Requirements<br/>SKIP"]
            NFRD3["NFR Design<br/>SKIP"]
            ID3["Infrastructure Design<br/>SKIP"]
            CG3["Code Generation<br/>EXECUTE"]
        end
        BT["Build and Test<br/>EXECUTE"]
    end

    subgraph OPERATIONS["OPERATIONS PHASE"]
        OPS["Operations<br/>PLACEHOLDER"]
    end

    Start --> WD
    WD --> RA
    RA --> US
    US --> WP
    WP --> AD
    AD --> UG
    UG --> FD1
    FD1 --> NFRA1
    NFRA1 --> NFRD1
    NFRD1 --> CG1
    CG1 --> FD2
    FD2 --> NFRA2
    NFRA2 --> NFRD2
    NFRD2 --> CG2
    CG2 --> FD3
    FD3 --> CG3
    CG3 --> BT
    BT --> End(["Complete"])

    style WD fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style RA fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style US fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style WP fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style RE fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style AD fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style UG fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style FD1 fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style NFRA1 fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style NFRD1 fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style ID1 fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style CG1 fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style FD2 fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style NFRA2 fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style NFRD2 fill:#FFA726,stroke:#E65100,stroke-width:3px,stroke-dasharray: 5 5,color:#000
    style ID2 fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style CG2 fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style FD3 fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style NFRA3 fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style NFRD3 fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style ID3 fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style CG3 fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style BT fill:#4CAF50,stroke:#1B5E20,stroke-width:3px,color:#fff
    style OPS fill:#BDBDBD,stroke:#424242,stroke-width:2px,stroke-dasharray: 5 5,color:#000
    style Start fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style End fill:#CE93D8,stroke:#6A1B9A,stroke-width:3px,color:#000
    style INCEPTION fill:#BBDEFB,stroke:#1565C0,stroke-width:3px,color:#000
    style CONSTRUCTION fill:#C8E6C9,stroke:#2E7D32,stroke-width:3px,color:#000
    style OPERATIONS fill:#FFF59D,stroke:#F57F17,stroke-width:3px,color:#000

    linkStyle default stroke:#333,stroke-width:2px
```

### Text Alternative

```
INCEPTION (completed/skipped/planned):
  Workspace Detection     → COMPLETED
  Reverse Engineering     → SKIPPED (greenfield)
  Requirements Analysis   → COMPLETED
  User Stories            → COMPLETED
  Workflow Planning       → COMPLETED
  Application Design      → EXECUTE
  Units Generation        → EXECUTE

CONSTRUCTION (sequential units):
  Unit 1 backend-ingestion → Functional Design, NFR Req/Design, Code Generation
  Unit 2 backend-rag       → Functional Design, NFR Req/Design, Code Generation
  Unit 3 frontend          → Code Generation only
  Build and Test           → EXECUTE

OPERATIONS:
  Operations               → PLACEHOLDER
```

---

## Phases to Execute

### INCEPTION PHASE

| Stage | Status | Rationale |
|-------|--------|-----------|
| Workspace Detection | COMPLETED | Greenfield confirmed |
| Reverse Engineering | SKIPPED | No existing codebase |
| Requirements Analysis | COMPLETED | requirements.md approved |
| User Stories | COMPLETED | 8 MVP stories + persona approved |
| Workflow Planning | COMPLETED | This document |
| Application Design | **EXECUTE** | New multi-component system: API, ingestion pipeline, RAG orchestrator, React UI — component boundaries and service contracts need definition |
| Units Generation | **EXECUTE** | Three distinct units with dependencies; supports learning RAG stages independently (NFR-4.1) |

### CONSTRUCTION PHASE

#### Unit 1: `backend-ingestion`
Document upload, text extraction, OCR, chunking, embedding, Pinecone indexing, SQLite metadata.

| Stage | Status | Rationale |
|-------|--------|-----------|
| Functional Design | **EXECUTE** | Complex business logic: dual chunking strategies, OCR fallback, sync pipeline |
| NFR Requirements | **EXECUTE** | File size limits, sync processing performance, free-tier Pinecone constraints |
| NFR Design | **EXECUTE** | Patterns for embedding model loading, error handling, Pinecone batch upsert |
| Infrastructure Design | **SKIP** | Local FastAPI + cloud Pinecone; no IaC or deployment architecture needed |
| Code Generation | **EXECUTE** | Always |

**Stories covered**: US-001, US-002, US-003, US-004

#### Unit 2: `backend-rag`
Manual RAG pipeline: retriever, context builder, guardrails, token counter, Gemini LLM client, chat API.

| Stage | Status | Rationale |
|-------|--------|-----------|
| Functional Design | **EXECUTE** | Complex orchestration, guardrails, prompt templates, session memory, retrieval thresholds |
| NFR Requirements | **EXECUTE** | Chat latency, token window limits, API key security, Gemini rate limits |
| NFR Design | **EXECUTE** | Modular pipeline patterns, grounding enforcement, injection heuristics |
| Infrastructure Design | **SKIP** | No deployment infrastructure; local API only |
| Code Generation | **EXECUTE** | Always |

**Stories covered**: US-005, US-006, US-007, US-008

#### Unit 3: `frontend`
React + Vite + shadcn/ui: document management UI, chat interface, citations display.

| Stage | Status | Rationale |
|-------|--------|-----------|
| Functional Design | **SKIP** | UI flows fully defined in user stories; no complex business logic |
| NFR Requirements | **SKIP** | Usability NFRs captured in requirements; standard React patterns |
| NFR Design | **SKIP** | No additional NFR patterns beyond requirements |
| Infrastructure Design | **SKIP** | Local Vite dev server only |
| Code Generation | **EXECUTE** | Always |

**Stories covered**: All US (UI layer for each journey)

#### Post-Units

| Stage | Status | Rationale |
|-------|--------|-----------|
| Build and Test | **EXECUTE** | End-to-end MVP validation: upload → index → query → cite |
| Operations | PLACEHOLDER | Future deployment/monitoring |

---

## Unit Dependency & Build Sequence

```text
  backend-ingestion          backend-rag              frontend
  (documents API,            (chat API, RAG            (React UI)
   Pinecone write)            pipeline, Pinecone read)
        |                          |                       |
        +------------+-------------+                       |
                     |                                     |
                     v                                     v
              Shared: SQLite schema,                Consumes both APIs
              Pinecone index, env config
```

**Build order** (mandatory):
1. **backend-ingestion** — creates documents, chunks, Pinecone vectors, SQLite records
2. **backend-rag** — depends on indexed vectors; exposes chat/query endpoints
3. **frontend** — consumes both backend APIs
4. **Build and Test** — integrated E2E verification

**Note**: Both backend units may live in a single Python package (`backend/`) with modular subpackages, or as a monolithic FastAPI app with clear module boundaries. Application Design will finalize structure.

---

## Proposed Repository Structure (Preview)

```text
rag-ai-dlc-test/
├── backend/
│   ├── app/
│   │   ├── api/              # FastAPI routes
│   │   ├── ingestion/        # Unit 1: upload, OCR, chunk, embed, index
│   │   ├── rag/              # Unit 2: retriever, orchestrator, guardrails, LLM
│   │   ├── models/           # SQLite models
│   │   └── config/           # Env-based configuration
│   ├── tests/
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/       # shadcn/ui components
│   │   ├── pages/            # Document management, Chat
│   │   └── api/              # React Query hooks
│   └── package.json
└── aidlc-docs/               # Documentation only
```

---

## Estimated Scope

| Metric | Estimate |
|--------|----------|
| **Inception stages remaining** | 2 (Application Design, Units Generation) |
| **Construction units** | 3 |
| **Design stages per unit** | 3–6 (varies) |
| **MVP user stories** | 8 |
| **External integrations** | Pinecone, Gemini, Tesseract, sentence-transformers |

---

## Success Criteria

- **Primary Goal**: Working local RAG app — upload document, ask question, receive cited Gemini answer with retrieval scores
- **Key Deliverables**: Backend ingestion module, backend RAG module, React frontend, build/test instructions
- **Quality Gates**:
  - All 8 user story acceptance criteria testable
  - All MVP functional requirements (FR-1 through FR-6.6) implemented
  - Manual RAG pipeline with no LangChain/LlamaIndex
  - Free-tier technologies only

---

## Stages Explicitly Skipped (Summary)

| Stage | Reason |
|-------|--------|
| Reverse Engineering | Greenfield — no existing code |
| Infrastructure Design (all units) | Local dev only; no cloud deployment or IaC |
| Functional Design (frontend) | UI flows defined in user stories |
| NFR Requirements/Design (frontend) | NFRs covered in requirements document |
| Operations | Placeholder phase |

---

## Extension Compliance (Workflow Planning)

| Extension | Status | Rationale |
|-----------|--------|-----------|
| Security Baseline | N/A | Disabled at Requirements Analysis |
| Resiliency Baseline | N/A | Disabled at Requirements Analysis |
| Property-Based Testing | N/A | Disabled at Requirements Analysis |
