# Affinix

An AI-powered job search and personalized career matching platform featuring autonomous LLM agents with multi-hop tool execution, conversational episodic memory, dynamic hybrid retrieval (Okapi BM25 + dense vector embeddings with Reciprocal Rank Fusion), and an automated evaluation benchmark suite.

**Live Deployment**: [https://affinix-n89g.onrender.com](https://affinix-n89g.onrender.com)  
**Repository**: [https://github.com/adnan275/Affinix](https://github.com/adnan275/Affinix)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/adnan275/Affinix)
[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template?template=https%3A%2F%2Fgithub.com%2Fadnan275%2FAffinix)

---

## Table of Contents
- [System Architecture](#system-architecture)
- [Hybrid Retrieval & Ranking Pipeline](#hybrid-retrieval--ranking-pipeline)
- [Autonomous Agent & Memory Execution Loop](#autonomous-agent--memory-execution-loop)
- [Database Schema & Entity Relationship](#database-schema--entity-relationship)
- [Evaluation & Benchmark Suite](#evaluation--benchmark-suite)
- [Live Stream Dynamic Ingestion](#live-stream-dynamic-ingestion)
- [Design System (60-30-10 Palette)](#design-system-60-30-10-palette)
- [API Reference](#api-reference)
- [Local Setup & Development](#local-setup--development)
- [Docker & Cloud Deployment](#docker--cloud-deployment)

---

## System Architecture

Affinix decouples retrieval, agent orchestration, and presentation layers for high throughput, low latency, and deterministic evaluation:

```mermaid
flowchart TD
    Client["Client / Web Browser<br/>(60-30-10 Polar White / Glacier Blue / Racing Red)"]
    
    subgraph API_Gateway ["FastAPI Core Application Layer"]
        HealthRoute["/api/health<br/>Index Healthcheck"]
        SearchRoute["/api/search<br/>Hybrid & Personalized Query"]
        AgentRoute["/api/agent/chat<br/>Tool Calling & Memory Session"]
        JobsRoute["/api/jobs<br/>CRUD & Stream Simulation"]
        CandidateRoute["/api/candidates<br/>Profile & Resume Extraction"]
        EvalRoute["/api/eval/run<br/>Benchmark Runner"]
    end

    subgraph Agent_Core ["Autonomous Agent Subsystem"]
        MemoryMgr["MemoryManager<br/>(Episodic & Conversation History)"]
        ToolReg["ToolRegistry<br/>(6 Executable Domain Tools)"]
        Orchestrator["AgentOrchestrator<br/>(Intent Parsing, Tool Calling, Structured JSON)"]
    end

    subgraph Retrieval_Engine ["Search & Retrieval Engine"]
        BM25["Okapi BM25 Inverted Index<br/>(Term Frequency, IDF, Length Norm)"]
        DenseVector["Dense Vector Store<br/>(Bi-Gram Feature Hasher & Cosine Distance)"]
        RRF["Reciprocal Rank Fusion (RRF)<br/>k = 60 Score Fusion"]
        Reranker["Multi-Factor Personalizer<br/>(Skills Overlap, Exp Fit, Salary Alignment)"]
    end

    subgraph Storage_Layer ["Persistence & Database Layer"]
        SQLiteDB[("SQLite 3 (WAL Mode)<br/>Foreign Keys, Multi-Column Indexes")]
    end

    Client -->|HTTP / JSON| API_Gateway
    SearchRoute --> Retrieval_Engine
    AgentRoute --> Agent_Core
    Agent_Core -->|Tool Execution| Retrieval_Engine
    Agent_Core -->|Session State| SQLiteDB
    Retrieval_Engine -->|Metadata Lookup| SQLiteDB
    JobsRoute -->|Live Stream Ingestion| Retrieval_Engine
    JobsRoute -->|Persist New Jobs| SQLiteDB
    EvalRoute -->|Benchmark Queries| Retrieval_Engine
    EvalRoute -->|Record Metric Runs| SQLiteDB
```

---

## Hybrid Retrieval & Ranking Pipeline

Job matching requires combining high-precision keyword signals (e.g., exact technology names like `Kafka`, `PyTorch`, `FastAPI`) with semantic intent matching (e.g., `building scalable systems`, `LLM pipelines`). Affinix executes a three-stage retrieval pipeline:

```mermaid
flowchart LR
    Query["Incoming Query<br/>+ Candidate ID"] --> Fork["Query Processor"]
    
    subgraph Stage1 ["Stage 1: Dual Index Retrieval"]
        Fork -->|Tokens| BM25["Okapi BM25 Index<br/>IDF Weighting"]
        Fork -->|Vector Embedding| Vector["Dense Encoder<br/>Cosine Similarity"]
    end

    subgraph Stage2 ["Stage 2: Score Blending"]
        BM25 --> RRF["Reciprocal Rank Fusion<br/>RRF(d) = Sum 1 / (60 + rank)"]
        Vector --> RRF
        RRF --> Filter["Faceted Filters<br/>(Seniority, Work Mode, Location)"]
    end

    subgraph Stage3 ["Stage 3: Personalization & Reranking"]
        Filter --> Rerank["Candidate-Job Reranker"]
        Candidate["Candidate Profile<br/>(Skills, Experience, Salary)"] --> Rerank
        Rerank --> Output["Ranked & Scored Opportunities<br/>+ Detailed Fit Breakdown"]
    end
```

### Mathematical Formulations

1. **Okapi BM25 Score**:
   $$\text{Score}_{\text{BM25}}(D, Q) = \sum_{q_i \in Q} \text{IDF}(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$
   Where $k_1 = 1.5$, $b = 0.75$, and $|D| / \text{avgdl}$ normalizes against job description length.

2. **Dense Vector Cosine Similarity**:
   $$\text{Sim}(Q, D) = \frac{\vec{v}_Q \cdot \vec{v}_D}{\|\vec{v}_Q\| \|\vec{v}_D\|}$$

3. **Reciprocal Rank Fusion (RRF)**:
   $$\text{RRF\_Score}(d) = \sum_{m \in \{\text{BM25}, \text{Dense}\}} \frac{1}{k + \text{rank}_m(d)} \quad (k = 60)$$

4. **Multi-Factor Candidate Personalization**:
   $$\text{Fit} = 0.35 \cdot S_{\text{skills}} + 0.20 \cdot S_{\text{experience}} + 0.15 \cdot S_{\text{salary}} + 0.15 \cdot S_{\text{semantic}} + 0.10 \cdot S_{\text{bm25}} + 0.05 \cdot S_{\text{workmode}}$$

---

## Autonomous Agent & Memory Execution Loop

The conversational agent maintains conversational state and candidate episodic preferences across sessions:

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Candidate
    participant Agent as AgentOrchestrator
    participant Memory as MemoryManager
    participant Tools as ToolRegistry
    participant Search as HybridRetriever
    participant DB as SQLite DB

    User->>Agent: "Find remote senior AI engineer positions and check fit"
    Agent->>Memory: get_conversation_history(session_id)
    Memory->>DB: Query agent_messages
    DB-->>Memory: Past 6 turns
    Agent->>Memory: get_memories()
    Memory->>DB: Query candidate_memories
    DB-->>Memory: Stored preferences (e.g. Remote Only)
    
    Note over Agent: Intent Recognition & Tool Planning
    Agent->>Tools: execute("search_jobs", query="senior AI engineer", work_mode="Remote")
    Tools->>Search: retrieve("senior AI engineer", filters)
    Search-->>Tools: Top 4 candidate jobs
    Tools-->>Agent: Structured job records

    Agent->>Tools: execute("match_candidate_to_job", job_id="job-ai-01")
    Tools-->>Agent: Detailed fit radar (Overlap: 85%, Missing: None)
    
    Agent->>Memory: append_message(role="assistant", content, tool_calls)
    Memory->>DB: Store assistant response + execution trace
    Agent-->>User: Structured response + live tool execution trace
```

---

## Database Schema & Entity Relationship

Normalized schema with foreign key constraints, composite unique indexes, and Write-Ahead Logging (WAL) for concurrent read-heavy operations:

```mermaid
erDiagram
    CANDIDATES ||--o{ CANDIDATE_SKILLS : possesses
    CANDIDATES ||--o{ RESUMES : submits
    CANDIDATES ||--o{ APPLICATIONS : files
    CANDIDATES ||--o{ CANDIDATE_MEMORIES : retains
    CANDIDATES ||--o{ AGENT_SESSIONS : participates
    JOBS ||--o{ APPLICATIONS : receives
    AGENT_SESSIONS ||--o{ AGENT_MESSAGES : records
    EVAL_RUNS ||--o{ EVAL_QUERY_RESULTS : evaluates

    JOBS {
        string id PK
        string title
        string company
        string description
        string requirements
        string skills
        string seniority_level
        string work_mode
        string location
        int salary_min
        int salary_max
        string status
        timestamp created_at
    }

    CANDIDATES {
        string id PK
        string full_name
        string email UK
        string headline
        string summary
        int years_experience
        string preferred_role
        string preferred_work_mode
        int expected_salary
        string location
        timestamp created_at
    }

    CANDIDATE_SKILLS {
        int id PK
        string candidate_id FK
        string skill_name
        string proficiency
        float years_experience
    }

    CANDIDATE_MEMORIES {
        string id PK
        string candidate_id FK
        string memory_type
        string memory_key
        string memory_value
        float confidence
        timestamp created_at
    }

    AGENT_SESSIONS {
        string session_id PK
        string candidate_id FK
        string title
        timestamp created_at
    }

    AGENT_MESSAGES {
        int id PK
        string session_id FK
        string role
        string content
        string tool_calls_json
        string tool_call_id
        timestamp created_at
    }

    EVAL_RUNS {
        string id PK
        string run_name
        string test_suite_name
        int total_queries
        float mrr
        float precision_at_3
        float precision_at_5
        float recall_at_5
        float ndcg_at_5
        float faithfulness_score
        float avg_latency_ms
        timestamp created_at
    }

    EVAL_QUERY_RESULTS {
        int id PK
        string run_id FK
        string query_text
        string retrieved_job_ids_json
        string expected_job_ids_json
        float precision_at_k
        float recall_at_k
        float ndcg
        string notes
    }
```

---

## Evaluation & Benchmark Suite

An automated evaluation framework measures both information retrieval accuracy and generation quality across realistic candidate queries:

```mermaid
flowchart TD
    Bench["Benchmark Query Dataset<br/>(10 Ground-Truth Test Cases)"] --> Runner["Evaluation Runner"]
    
    subgraph Metrics ["Measured Metrics"]
        Runner --> MRR["Mean Reciprocal Rank (MRR)<br/>Target: > 0.80"]
        Runner --> NDCG["NDCG@5<br/>Rank Quality"]
        Runner --> Prec["Precision@3 & Precision@5<br/>Top-K Relevance"]
        Runner --> Rec["Recall@5<br/>Candidate Coverage"]
        Runner --> Faith["Faithfulness / Grounding Score<br/>RAG Context Groundedness"]
        Runner --> Latency["Inference Latency<br/>Measured in milliseconds"]
    end

    Metrics --> Report["Evaluation Report & Database Persistence"]
    Report --> UI["Real-time Benchmark Dashboard"]
```

### Benchmark Metrics Defined

- **Mean Reciprocal Rank (MRR)**:
  $$\text{MRR} = \frac{1}{|Q|} \sum_{i=1}^{|Q|} \frac{1}{\text{rank}_i}$$
- **Discounted Cumulative Gain (NDCG@K)**:
  $$\text{DCG}_K = \sum_{i=1}^K \frac{2^{\text{rel}_i} - 1}{\log_2(i + 1)}, \quad \text{NDCG}_K = \frac{\text{DCG}_K}{\text{IDCG}_K}$$
- **RAG Faithfulness Score**: Measures the fraction of generated statements grounded directly in retrieved job requirements to prevent hallucinations.

---

## Live Stream Dynamic Ingestion

To address real-world scenarios where job indices change continuously (jobs added, closed, updated), Affinix features an incremental ingestion pipeline:

```mermaid
flowchart LR
    Event["Stream Event<br/>(New Job Post)"] --> Normalize["Schema Validation<br/>& Normalization"]
    Normalize --> DBWrite["Atomic Write to SQLite<br/>(WAL Mode)"]
    Normalize --> Inverted["Incremental BM25 Inversion<br/>(Token Postings Update)"]
    Normalize --> VectorStore["Vector Store Insert<br/>(Unit-Normalized Embedding)"]
    Inverted --> Ready["Zero-Downtime Query Ready"]
    VectorStore --> Ready
```

---

## Design System (60-30-10 Palette)

The frontend interface strictly implements the **60-30-10** color rule for professional visual hierarchy:

- **60% Main (Polar White — `#F8FAFC` / `#FFFFFF`)**:
  Canvas background, primary container surfaces, and clean high-contrast text layout.
- **30% Secondary (Glacier Blue — `#F1F5F9` / `#E2E8F0` / `#CBD5E1`)**:
  Panel headers, structural borders, metadata badges (seniority, work mode, location), and secondary buttons.
- **10% Accent (Racing Red — `#E4002B` / `rgb(228, 0, 43)`)**:
  Primary action buttons ("Send", "Search Jobs", "Ingest Job", "Run Benchmark"), active navigation tabs, live pulses, and match fit indicators.

---

## API Reference

### Search
- `POST /api/search`
  - Body: `{"query": string, "mode": "hybrid" | "semantic" | "bm25", "seniority": string, "work_mode": string, "candidate_id": string, "limit": int}`
  - Returns: Scored jobs with multi-factor breakdown.

### Agent
- `POST /api/agent/chat`
  - Body: `{"session_id": string, "candidate_id": string, "message": string}`
  - Returns: Agent response, structured reasoning, tool calls trace, and memory.
- `GET /api/agent/memory/{candidate_id}`
  - Returns: Stored candidate preferences and constraints.

### Jobs
- `GET /api/jobs`: List all active jobs.
- `POST /api/jobs`: Create new job listing.
- `POST /api/jobs/simulate-ingest`: Simulate an incoming streaming job event.

### Candidates
- `GET /api/candidates`: List candidates.
- `POST /api/candidates/parse-resume`: Zero-shot skill extraction from freeform text.

### Evaluation
- `POST /api/eval/run?mode=hybrid`: Execute evaluation suite against live index.
- `GET /api/eval/history`: Retrieve historical benchmark runs.

---

## Local Setup & Development

### 1. Clone Repository
```bash
git clone https://github.com/adnan275/Affinix.git
cd Affinix
```

### 2. Backend Setup
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Frontend Setup & Build
```bash
cd frontend
npm install
npm run build
cd ..
```

### 4. Run Application
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
Open `http://localhost:8000` to access the full-stack application.

---

## Running Automated Tests

Run the full pytest suite:

```bash
pytest -v
```

All 9 unit and integration tests verify BM25 indexing, dense vector similarity, hybrid RRF retrieval, agent tool execution, candidate-job reranking, and evaluation metrics.

---

## Docker & Cloud Deployment

### Docker Compose
```bash
docker compose up --build
```

### Render Deployment
Affinix is pre-configured with `render.yaml` Blueprint specification:
1. Log in to [dashboard.render.com](https://dashboard.render.com).
2. Create **New Web Service** and link `adnan275/Affinix`.
3. Render automatically builds the multi-stage Docker image and deploys to a live public URL.
