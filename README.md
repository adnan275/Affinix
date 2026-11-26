# Affinix

An AI-powered job matching and semantic search platform featuring autonomous LLM agents with multi-hop tool execution, conversational episodic memory, dynamic hybrid retrieval (BM25 + dense vector embeddings with Reciprocal Rank Fusion), and an automated evaluation benchmark suite.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/adnan275/Affinix)
[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template?template=https%3A%2F%2Fgithub.com%2Fadnan275%2FAffinix)

---

## Architectural Overview

Affinix is designed to address the challenges of large, constantly changing job indices and candidate matching:

```
+-----------------------------------------------------------------------------------+
|                                  Affinix Web UI                                   |
|       (Dark Aesthetic, Agent Playground, Hybrid Search, Evals, Live Stream)       |
+---------------------------------------------------------+-------------------------+
                                                          | HTTP / JSON
                                                          v
+-----------------------------------------------------------------------------------+
|                                   FastAPI Core                                    |
|   /api/agent/chat  |  /api/search  |  /api/jobs  |  /api/candidates  |  /api/eval |
+-----------------------------+-----------------------------------+-----------------+
                              |                                   |
                              v                                   v
+-----------------------------------------------+   +-------------------------------+
|             Autonomous LLM Agent              |   |     Hybrid Retrieval Engine   |
| - Episodic & Short-term Memory                |   | - Okapi BM25 Inverted Index   |
| - Tool Dispatcher (Search, Pitch, Fit, Upskill)|  | - Dense Vector Cosine Similarity|
| - Structured Pydantic Output Generation       |   | - Reciprocal Rank Fusion (RRF)|
+-----------------------------------------------+   +---------------+---------------+
                                                                    |
                              +-------------------------------------+
                              v
+-----------------------------------------------------------------------------------+
|                        Personalized Candidate Reranker                            |
|  - Skill Taxonomy Weighted Overlap  - Experience Level Alignment                  |
|  - Expected Salary Compatibility    - Work Mode / Location Affinity               |
+-----------------------------------------------------------------------------------+
                              |
                              v
+-----------------------------------------------------------------------------------+
|                            Storage & Index Layer                                  |
|   SQLite WAL Mode / PostgreSQL Ready  |  Real-time Dynamic Ingestion Stream       |
+-----------------------------------------------------------------------------------+
```

---

## Core Capabilities

### 1. Autonomous LLM Agent with Tool Calling and Memory
- **Episodic Context Memory**: Stores candidate work mode preferences, target compensation, and constraints across sessions.
- **Structured Tool Execution**: Dispatches tools including `search_jobs`, `match_candidate_to_job`, `extract_skills_from_text`, `generate_personalized_pitch`, `recommend_learning_roadmap`, and `save_candidate_preference`.
- **Structured Outputs**: Formulates reasoning chains with explicit intent classification, execution traces, and structured JSON payloads.

### 2. Hybrid Retrieval: BM25 + Dense Semantic Embeddings + RRF
- **Okapi BM25 Inverted Index**: Computes term frequency and inverse document frequency with length normalization:
  $$\text{Score}_{\text{BM25}}(D, Q) = \sum_{q_i \in Q} \text{IDF}(q_i) \cdot \frac{f(q_i, D) \cdot (k_1 + 1)}{f(q_i, D) + k_1 \cdot \left(1 - b + b \cdot \frac{|D|}{\text{avgdl}}\right)}$$
- **Dense Vector Search**: Encodes token and bi-gram feature hashes into normalized hypersphere vectors for cosine similarity search.
- **Reciprocal Rank Fusion (RRF)**: Combines rankings robustly without requiring cross-score calibration:
  $$\text{RRF\_Score}(d) = \sum_{m \in \{\text{BM25}, \text{Dense}\}} \frac{1}{k + \text{rank}_m(d)} \quad (k = 60)$$

### 3. Dynamic Real-Time Ingestion
- Accommodates constantly changing job postings. Incoming job stream updates are indexed into both the inverted index and vector store in real-time without restarting the backend or rebuilding from scratch.

### 4. Comprehensive Evaluation Benchmark Suite
- **Retrieval Metrics**: Mean Reciprocal Rank (MRR), Precision@K, Recall@K, and Normalized Discounted Cumulative Gain (NDCG@K).
- **RAG & Grounding Metric**: Faithfulness score evaluating whether generated application pitches and recommendations are grounded in retrieved source context.
- Automated runner with persistent SQLite benchmark history.

---

## Database Schema Design

The relational schema is normalized with foreign keys, indexes, and write-ahead logging (WAL):

- `jobs`: Stores title, company, description, requirements, skills (JSON), seniority_level, work_mode, location, salary range, and status. Indexed on `status`, `seniority_level`, `work_mode`, and `created_at`.
- `candidates`: Stores candidate profiles, contact info, headline, experience years, preferred role, and salary targets.
- `candidate_skills`: Normalized skill entities with proficiency rating and years of experience. Indexed on `skill_name` and `candidate_id`.
- `resumes`: Raw resume text and parsed structured representations.
- `candidate_memories`: Long-term key-value preferences, career goals, and constraints.
- `agent_sessions` & `agent_messages`: Multi-turn conversational memory with tool execution history.
- `eval_runs` & `eval_query_results`: Benchmark runs, aggregate scores, and per-query ground truth comparisons.

---

## Cloud Deployment

Affinix includes pre-configured deployment blueprints for multiple cloud providers:

### Option 1: Render (Recommended, Free Tier)
1. Click the **Deploy to Render** button at the top of the repository, or log in to [Render](https://render.com).
2. Choose **New** -> **Blueprint**, select your `Affinix` repository.
3. Render automatically reads `render.yaml`, sets up the Python environment, builds the frontend, and launches the application with an instant HTTPS public URL.

### Option 2: Railway
1. Click the **Deploy on Railway** button or create a project on [Railway](https://railway.app).
2. Link `https://github.com/adnan275/Affinix`.
3. Railway automatically detects the multi-stage `Dockerfile` and deploys it.

### Option 3: Fly.io
Deploy in one command with the Fly CLI:
```bash
fly launch
fly deploy
```

---

## Local Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/adnan275/Affinix.git
   cd Affinix
   ```

2. **Backend Setup**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Frontend Setup & Build**:
   ```bash
   cd frontend
   npm install
   npm run build
   cd ..
   ```

4. **Run Application**:
   ```bash
   uvicorn backend.main:app --host 0.0.0.0 --port 8000
   ```
   Open `http://localhost:8000` in your browser. The single FastAPI server serves both the REST API and the dark theme frontend.

---

## Docker Deployment

Build and run using Docker Compose:

```bash
docker compose up --build
```

Access the application at `http://localhost:8000`.

---

## Running Automated Tests

Run the full pytest suite:

```bash
pytest -v
```

All 9 unit and integration tests verify BM25 indexing, dense vector similarity, hybrid RRF retrieval, agent tool execution, candidate-job reranking, and evaluation metrics.
