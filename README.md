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
    Client["Web Browser - 60-30-10 Polar UI"]

    subgraph Gateway [FastAPI Core Application Layer]
        SearchRoute["API Search: Hybrid Query"]
        AgentRoute["API Agent: Chat & Memory"]
        JobsRoute["API Jobs: Ingestion & CRUD"]
        EvalRoute["API Eval: Benchmark Runner"]
    end

    subgraph AgentSystem [Autonomous Agent Subsystem]
        Orchestrator["Agent Orchestrator"]
        MemoryMgr["Memory Manager"]
        ToolReg["Tool Registry"]
    end

    subgraph RetrievalEngine [Search & Retrieval Engine]
        BM25["Okapi BM25 Index"]
        DenseVector["Dense Vector Store"]
        RRF["Reciprocal Rank Fusion"]
        Reranker["Candidate-Job Personalizer"]
    end

    subgraph Storage [Persistence Layer]
        SQLiteDB[("SQLite WAL Database")]
    end

    Client --> SearchRoute
    Client --> AgentRoute
    Client --> JobsRoute
    Client --> EvalRoute

    SearchRoute --> BM25
    SearchRoute --> DenseVector
    BM25 --> RRF
    DenseVector --> RRF
    RRF --> Reranker

    AgentRoute --> Orchestrator
    Orchestrator --> MemoryMgr
    Orchestrator --> ToolReg
    ToolReg --> Reranker
    ToolReg --> BM25

    JobsRoute --> BM25
    JobsRoute --> DenseVector
    JobsRoute --> SQLiteDB

    EvalRoute --> RRF
    EvalRoute --> SQLiteDB

    MemoryMgr --> SQLiteDB
    Reranker --> SQLiteDB
```

---

## Hybrid Retrieval & Ranking Pipeline

Job matching requires combining high-precision keyword signals (such as exact technology names like `Kafka`, `PyTorch`, `FastAPI`) with semantic intent matching (such as `building scalable distributed systems`, `LLM agent workflows`). Affinix executes a three-stage retrieval pipeline:

```mermaid
flowchart LR
    Query[Search Query and Candidate ID] --> Parser[Query Tokenizer]
    
    Parser --> BM25[BM25 Index - Keyword Match]
    Parser --> Vector[Dense Hasher - Semantic Match]
    
    BM25 --> Fusion[Reciprocal Rank Fusion k=60]
    Vector --> Fusion
    
    Fusion --> Filter[Faceted Metadata Filters]
    Filter --> Personalizer[Personalization Reranker]
    Profile[(Candidate Profile)] --> Personalizer
    
    Personalizer --> Results[Ranked Opportunities with Score Breakdown]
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
    actor User as User
    participant Agent as AgentOrchestrator
    participant Memory as MemoryManager
    participant Tools as ToolRegistry
    participant Search as HybridRetriever
    participant DB as SQLite Database

    User->>Agent: Find remote senior AI engineer positions and check fit
    Agent->>Memory: get_conversation_history(session_id)
    Memory->>DB: Query agent_messages
    DB-->>Memory: Past turns
    Agent->>Memory: get_memories()
    Memory->>DB: Query candidate_memories
    DB-->>Memory: Stored preferences (Remote only)
    
    Agent->>Tools: execute search_jobs(query, work_mode)
    Tools->>Search: retrieve(query, filters)
    Search-->>Tools: Top candidate jobs
    Tools-->>Agent: Structured job records

    Agent->>Tools: execute match_candidate_to_job(job_id)
    Tools-->>Agent: Detailed fit radar (Overlap: 85%)
    
    Agent->>Memory: append_message(role, content, tool_calls)
    Memory->>DB: Store assistant response and execution trace
    Agent-->>User: Structured response and execution trace
```

---

## Database Schema & Entity Relationship

Normalized schema with foreign key constraints, composite unique indexes, and Write-Ahead Logging (WAL) for concurrent read-heavy operations:

```mermaid
erDiagram
    CANDIDATES ||--o{ CANDIDATE_SKILLS : has
    CANDIDATES ||--o{ RESUMES : submits
    CANDIDATES ||--o{ APPLICATIONS : files
    CANDIDATES ||--o{ CANDIDATE_MEMORIES : retains
    CANDIDATES ||--o{ AGENT_SESSIONS : owns
    JOBS ||--o{ APPLICATIONS : target
    AGENT_SESSIONS ||--o{ AGENT_MESSAGES : logs
    EVAL_RUNS ||--o{ EVAL_QUERY_RESULTS : contains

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
        string created_at
    }

    CANDIDATES {
        string id PK
        string full_name
        string email
        string headline
        string summary
        int years_experience
        string preferred_role
        string preferred_work_mode
        int expected_salary
        string location
        string created_at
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
        string created_at
    }

    AGENT_SESSIONS {
        string session_id PK
        string candidate_id FK
        string title
        string created_at
    }

    AGENT_MESSAGES {
        int id PK
        string session_id FK
        string role
        string content
        string tool_calls_json
        string tool_call_id
        string created_at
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
        string created_at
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
    Bench[Benchmark Query Dataset - 10 Test Cases] --> Runner[Evaluation Runner]
    
    Runner --> MRR[Mean Reciprocal Rank - Target gt 0.80]
    Runner --> NDCG[NDCG at 5 - Rank Quality]
    Runner --> Prec[Precision at 3 and 5 - Accuracy]
    Runner --> Rec[Recall at 5 - Candidate Coverage]
    Runner --> Faith[Faithfulness - RAG Grounding]
    Runner --> Latency[Latency - Execution Speed]

    MRR --> Report[Evaluation Report and DB Persistence]
    NDCG --> Report
    Prec --> Report
    Rec --> Report
    Faith --> Report
    Latency --> Report

    Report --> Dashboard[Real-Time Benchmark Dashboard]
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
    Event[Incoming Stream Event - New Job] --> Validation[Schema Validation and Normalization]
    Validation --> DBWrite[Atomic Write to SQLite WAL]
    Validation --> BM25Update[Incremental BM25 Inverted Postings]
    Validation --> VectorUpdate[Dense Vector Store Insert]
    BM25Update --> Live[Zero-Downtime Query Ready]
    VectorUpdate --> Live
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
