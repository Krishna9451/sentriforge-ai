# SentriForge AI

**Investigate. Verify. Resolve.**

An agentic AI portfolio platform for simulated industrial software diagnostics, evidence retrieval, anomaly detection and human-approved software testing.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-16836b) ![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white) ![Docker](https://img.shields.io/badge/Deployment-Docker-2496ED?logo=docker&logoColor=white)

![SentriForge investigation dashboard](screenshots/dashboard-sentriforge-ai.png)

> Software-only demonstration. All sensor data, manuals and alarm thresholds are fictional. This project is not connected to industrial equipment and is not affiliated with Emerson. It is an AI-assisted implementation that has been locally integrated, debugged and tested.

## What it does

SentriForge investigates synthetic incidents involving temperature, pressure, CPU utilization, packet loss and network latency. A bounded LLM supervisor invokes tools, retrieves evidence and proposes tests. Separate diagnostic and QA reviewers assess the findings, and an advisory LLM judge checks the claims against evidence. Only a human approval decision enables execution of predefined simulated boundary tests.

## Features

- **Agent orchestration:** live Groq tool calling, LangGraph supervisor/reviewer workflow, bounded execution and deterministic offline fallback.
- **Machine learning:** Random Forest anomaly classifier, independent threshold checks, reproducible holdout evaluation and baseline comparison.
- **Retrieval:** TF-IDF baseline or all-MiniLM-L6-v2 semantic embeddings with an in-memory FAISS index over fictional technical manuals.
- **AI reliability:** input validation, sensitive-data redaction, tool allowlisting, Pydantic structured outputs, normalization and bounded review validation retries.
- **Evaluation:** retrieval hit rates, guardrail and workflow checks, and LLM-as-a-Judge faithfulness assessment.
- **Human-in-the-loop:** explicit approval or rejection before simulated boundary tests; no arbitrary generated code or physical actions.
- **Memory and observability:** SQLite incident history, tool and graph timings, supervisor token usage, optional LangSmith execution metadata export.
- **MCP:** separate stdio server exposing three read-only analysis and proposal tools, verified with a client smoke test.
- **Deployment:** FastAPI dashboard, Docker health check, automated tests and a GitHub Actions workflow.

## Architecture

```mermaid
flowchart TD
    U[Browser dashboard / FastAPI] --> G[Input validation and redaction]
    G --> S[Bounded Groq supervisor]
    S --> T[Allowlisted tools]
    T --> M[Random Forest and thresholds]
    T --> R[TF-IDF or semantic FAISS retrieval]
    T --> L[Simulated logs and test proposals]
    T --> DB[SQLite incident memory]
    M --> E[Structured evidence report]
    R --> E
    L --> E
    DB --> E
    S -->|Provider failure| F[Deterministic fallback]
    F --> E
    E --> H{Live graph review enabled?}
    H -->|Yes| D[Diagnostic reviewer]
    D --> Q[QA reviewer]
    Q --> J[Advisory faithfulness judge]
    J --> A{Human approval}
    H -->|No or fallback| A
    A -->|Approve| X[Allowlisted boundary tests]
    A -->|Reject| N[No execution]
    X --> P[Persist incident and results]
    N --> P
```

The reviewers are specialized LLM calls orchestrated by a graph, not autonomous tool-executing subagents. The MCP server is a separate interface; the supervisor's internal tools do not require MCP transport. The judge is advisory, not an authorization gate. Local execution tracing and optional LangSmith metadata export support debugging.

## Technology stack

| Area | Tools |
|---|---|
| LLM and workflow | Groq, LangGraph |
| ML and data | Python, NumPy, scikit-learn |
| RAG | Sentence Transformers, FAISS, TF-IDF |
| Validation and storage | Pydantic, SQLite |
| Tool protocol | MCP / FastMCP |
| Observability | Local traces, LangSmith |
| Application | FastAPI, HTML, CSS, JavaScript |
| Testing and delivery | Pytest, Docker, GitHub Actions |

## Quick start with uv

Python 3.12 is recommended for a reproducible setup. From the repository root:

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements-advanced.txt
cp .env.example .env
python -m uvicorn sentriforge.api:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000) or [API documentation](http://127.0.0.1:8000/docs). Offline mode with TF-IDF works without an LLM API key. A traditional `python3 -m venv .venv` and `pip install -r requirements-advanced.txt` setup also works.

### Live agent and semantic retrieval

```bash
uv pip install -r requirements-optional.txt
```

Edit `.env` locally (do not commit it):

```dotenv
GROQ_API_KEY=your_key_here
GROQ_MODEL=openai/gpt-oss-20b
GROQ_MAX_COMPLETION_TOKENS=4096
RETRIEVAL_BACKEND=semantic
SENTRIFORGE_ORCHESTRATION=langgraph
SENTRIFORGE_LANGSMITH=false
```

Obtain a key from [Groq](https://console.groq.com/keys). Restart the application, choose live Groq mode, and select a scenario. Semantic retrieval downloads the embedding model on first use. Network access, model availability and provider quota are required for live calls.

To enable optional LangSmith execution metadata export, set `SENTRIFORGE_LANGSMITH=true`, `LANGSMITH_API_KEY` and `LANGSMITH_PROJECT=sentriforge-ai` in `.env`. Raw prompts and documents are not intentionally exported by this metadata integration. Do not use confidential data.

### Demonstration

1. Select **Mixed incident**, choose live Groq mode and enter `Investigate the anomalies and recommend safe boundary-value tests.`
2. Inspect the anomaly classification, threshold violations, retrieved sources and proposed tests.
3. Inspect diagnostic and QA reviews, faithfulness verdict and graph trace.
4. Approve simulated tests and inspect results. Rejection must leave tests unexecuted.
5. Run another incident and inspect incident history. Use only fictional inputs.

## Verified evaluation results

Local verification reported on December 3, 2026. The classifier was trained on 1,800 synthetic samples and evaluated on 600 independently seeded synthetic holdout samples.

| Metric | Random Forest | Threshold baseline |
|---|---:|---:|
| Accuracy | 99.83% | 95.33% |
| Precision | 99.64% | 99.60% |
| Recall | 100% | 90.15% |
| F1 | 99.82% | 94.64% |

F1 improvement: **5.18 percentage points** on this synthetic holdout set.

Random Forest confusion matrix (actual rows, predicted columns; normal then anomaly):

```text
[[325,   1],
 [  0, 274]]
```

| Verification | Observed result |
|---|---|
| Automated Pytest suite | 24 passed |
| Guardrail sanity cases | 8/8 |
| Retrieval hit@1 / hit@3 | 5/5 / 5/5 |
| Workflow sanity cases | 6/6 |
| MCP smoke test | 3/3 tools passed |
| Live judge calibration | 4/4 labelled synthetic claims |
| Live LangGraph demo | 4/4 stages completed in a successful run |
| Approved mixed-incident tests | 4/4 tests, 12/12 boundary checks |
| LangSmith | Successful metadata trace export |
| Docker | Image built, application started, health check passed (TF-IDF) |

The numbers are reproducible demo results, not general industrial or security benchmarks. Live LLM outputs are variable. The judge can miss unsupported statements, and reviewer retries can still be exhausted.

```bash
python -m pytest -q
python -m scripts.evaluate
python -m scripts.mcp_smoke
python -m scripts.judge_eval
```

`evaluate` saves `runtime/evaluation.json`; the judge script requires a live Groq key. MCP smoke testing exercises `analyze_scenario`, `search_manuals` and `propose_tests`. GitHub Actions configuration is included; remote CI status must be checked after publication.

## Screenshots

### Agent orchestration

![Successful LangGraph stages](screenshots/langgraph-test.png)

<details>
<summary>Diagnostic and QA reviewer outputs</summary>

![Specialist reviews](screenshots/specialist-reviews.png)

</details>

### Evaluation and integration tests

![24 passing automated tests](screenshots/automated-tests.png)

![MCP client smoke test](screenshots/mcp-verification.png)

<details>
<summary>Machine learning evaluation output</summary>

![Synthetic model evaluation](screenshots/ml-evaluation.png)

</details>

### Observability and deployment

![LangSmith execution metadata](screenshots/langsmith-tracing.png)

LangSmith currently records execution-level metadata, not individually instrumented model or tool spans.

![Docker build and healthy container](screenshots/docker-running.png)

<details>
<summary>FastAPI server logs</summary>

![Application server](screenshots/running-app.png)

</details>

## Docker

The lean image uses TF-IDF and direct orchestration. Run on localhost, with a named volume for persistent incident history:

```bash
docker build -t sentriforge-ai:v1.1 .
docker run --rm --name sentriforge-ai \
  --env-file .env \
  -e RETRIEVAL_BACKEND=tfidf \
  -e SENTRIFORGE_ORCHESTRATION=direct \
  -v sentriforge-data:/app/runtime \
  -p 127.0.0.1:8001:8000 sentriforge-ai:v1.1
```

Open http://127.0.0.1:8001. In a second terminal:

```bash
docker inspect --format='{{.State.Health.Status}}' sentriforge-ai
```

To package the advanced orchestration dependencies, use `docker build --build-arg ADVANCED=true -t sentriforge-ai:advanced .` and set `SENTRIFORGE_ORCHESTRATION=langgraph` at runtime. The advanced image build and full live graph in Docker are separate verification targets. Semantic embeddings are not included in the supplied Dockerfile.

## Repository structure

```text
sentriforge-ai/
├── sentriforge/
│   ├── agent.py          # bounded LLM tool loop and fallback
│   ├── graph.py          # LangGraph orchestration
│   ├── review.py         # specialist review and judge schemas
│   ├── simulator.py      # synthetic sensor scenarios
│   ├── ml.py             # model training and inference
│   ├── retrieval.py      # TF-IDF / semantic retrieval
│   ├── guardrails.py     # heuristic checks and redaction
│   ├── qa.py             # test proposals and runner
│   ├── store.py          # SQLite incident history
│   ├── observability.py  # metadata trace export
│   ├── mcp_server.py     # MCP tools
│   └── api.py            # FastAPI service
├── knowledge/           # fictional manuals
├── static/              # browser interface
├── scripts/             # evaluation and smoke-test commands
├── tests/               # automated tests
├── screenshots/         # local verification evidence
├── examples/            # example reports and evaluation results
├── .github/workflows/   # CI configuration
├── requirements*.txt
├── Dockerfile
├── .env.example
└── README.md
```

## Limitations and next steps

- Synthetic distributions and a small manual corpus limit the external validity of ML and retrieval metrics.
- Guardrails are heuristic checks, not comprehensive prompt-injection defenses. Restricted tools and explicit test approval are the enforcement boundaries.
- Live reviewers and the judge are probabilistic; validated structure does not establish factual correctness. Supervisor prose may be absent even when the evidence report completes.
- Add larger independent evaluation datasets, deterministic claim checks, schema-constrained generation, more comprehensive retry tests, and deeper model/tool span instrumentation.
- The app is a local portfolio prototype without production authentication, authorization, rate limits or operational safety certification. Never expose it directly to a public network or use it to control equipment.

See [LEARNING_GUIDE.md](LEARNING_GUIDE.md) for concepts and [UPGRADE.md](UPGRADE.md) for the original advanced feature setup.
