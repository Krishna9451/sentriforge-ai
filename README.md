# SentriForge AI

SentriForge investigates simulated industrial incidents and proposes software tests. A LangGraph workflow combines anomaly detection, SPARQL lookups and manual retrieval. A human decides whether to run the proposed tests.

[Quick start](#quick-start-with-uv) · [Architecture](#architecture) · [Evaluation gates](#evaluation-gates) · [Knowledge design](docs/knowledge-architecture.md)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-16836b) ![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white) ![Docker](https://img.shields.io/badge/Deployment-Docker-2496ED?logo=docker&logoColor=white)

![SentriForge investigation dashboard](screenshots/dashboard-sentriforge-ai.png)

> Software-only demonstration. All sensor data, manuals and alarm thresholds are fictional. This project is not connected to industrial equipment and is not affiliated with Emerson. It is an AI-assisted implementation that has been locally integrated, debugged and tested.

## Example investigation

In a recorded network scenario, packet loss reached **13.45%** and latency reached **342.08 ms**. Both exceeded the simulator's limits of 5% and 250 ms.

| Question | Evidence |
|---|---|
| What crossed a limit? | The simulator compares readings with configured thresholds. A Random Forest independently classifies the incident. |
| Which component is involved? | Both sensors map to the Network component and the CommunicationsWarning alarm in the RDF graph. |
| What could explain the readings? | The network manual lists possible causes. The readings alone cannot establish a root cause. |
| What should the software test? | Check packet loss at 4%, 5% and 6%, and latency at 249, 250 and 251 ms. The simulated alarm should fire only above the limit. |

All six boundary checks passed after approval in this example. The application stores incident history in SQLite and records tool timings, graph stages and supervisor token usage.

## Architecture

```mermaid
flowchart TD
    U[Browser dashboard / FastAPI] --> G[Input validation and redaction]
    G --> S[Bounded Groq supervisor]
    S --> T[Allowlisted tools]
    T --> M[Random Forest and thresholds]
    T --> R[TF-IDF or semantic FAISS retrieval]
    T --> O[SPARQL sensor lookup]
    O -->|Internal tool result| S
    MCP[FastMCP stdio server] -. shares lookup function .- O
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

The supervisor can call six internal tools. Its tool loop has a bounded number of rounds and a deterministic fallback if the provider fails. The reviewers assess the resulting evidence. The judge advises on faithfulness. Only a human can authorize predefined simulated tests.

### Ontology and tool interfaces

[The Turtle file](knowledge/sensors.ttl) defines sensors, components and alarms using RDF and OWL vocabulary. [The lookup module](sentriforge/ontology.py) uses RDFLib to run a SPARQL query with a bound sensor identifier. Validation checks that each expected sensor monitors one component and triggers one alarm of the correct type.

| Sensor | Component | Alarm |
|---|---|---|
| temperature | ThermalSystem | HighTemperature |
| pressure | PressureSystem | HighPressure |
| cpu | Processor | HighLoad |
| packet_loss | Network | CommunicationsWarning |
| latency | Network | CommunicationsWarning |

The supervisor calls `lookup_alarm` directly. The separate MCP server exposes the same lookup as `get_alarm_details`, alongside `analyze_scenario`, `search_manuals` and `propose_tests`. None of the four MCP tools executes tests.

The ontology answers relationship questions. The retrieval index supplies manual excerpts, prompts guide the agent, and Python enforces thresholds and approval. See [knowledge placement decisions](docs/knowledge-architecture.md).

## Technology stack

| Area | Tools |
|---|---|
| LLM and workflow | Groq, LangGraph |
| ML and data | Python, NumPy, scikit-learn |
| Knowledge graph | RDFLib, RDF/OWL, Turtle, SPARQL |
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

### Try the ontology offline

From the repository root, run

```bash
python -m sentriforge.ontology
python -c "from sentriforge.ontology import lookup_alarm; print(lookup_alarm('latency'))"
```

The lookup should return `Network` and `CommunicationsWarning`. It describes the configured relationship. A current reading is required to decide whether an alarm is active.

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

## Evaluation gates

The workflow runs Pytest, offline evaluations, the regression gate, an MCP smoke test, and Docker build and container checks. It uses pip and Docker layer caches. The gate compares results with [reviewed minimum scores](scripts/eval_baseline.json). A failing gate stops subsequent build steps. The workflow attempts to upload available evaluation reports even after failure.

| Check | Reported result | Minimum |
|---|---:|---:|
| Guardrail accuracy | 8/8 | 100% |
| TF-IDF hit@1 | 5/5 | 100% |
| TF-IDF hit@3 | 5/5 | 100% |
| Workflow success | 6/6 | 100% |
| Live judge calibration | 4/4 | 100% |

These small synthetic suites make one missed case enough to fail a gate. The offline scores cover TF-IDF only. The live judge checks supported versus unsupported claims and can vary between runs.

### Run locally

Run the offline checks without a Groq key. The supervisor integration test uses a mock provider to check tool execution.

```bash
python -m pytest -q
RETRIEVAL_BACKEND=tfidf python -m scripts.evaluate && python -m scripts.eval_gate
python -m scripts.mcp_smoke
```

For live calibration, configure `GROQ_API_KEY` locally. This command sends synthetic evidence to Groq and consumes API quota.

```bash
RETRIEVAL_BACKEND=tfidf python -m scripts.judge_eval && python -m scripts.eval_gate --judge
```

### Read a CI run

- **Push or pull request** — Open the test job summary for offline scores. Inspect `runtime/evaluation.json` in the evaluation artifact for individual cases.
- **Push to main or manual run on main** — After the test job passes, the live judge job uses the `GROQ_API_KEY` repository secret. A missing key fails that job. The optional `GROQ_MODEL` variable selects the judge model.
- **Model changes** — Run the workflow on main after changing the model variable. Compare the model identifier and case verdicts in `runtime/judge-evaluation.json` with the previous artifact. The gate checks a fixed minimum score.

See [CI workflow](.github/workflows/ci.yml) and [regression gate](scripts/eval_gate.py).

## Classifier results

The classifier trained on 1,800 synthetic samples and was evaluated on 600 independently seeded synthetic holdout samples.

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

The only classification error in this holdout was one false positive. Performance on real equipment has not been evaluated.

## Screenshots

### Agent orchestration

![Successful LangGraph stages](screenshots/langgraph-test.png)

<details>
<summary>Diagnostic and QA reviewer outputs</summary>

![Specialist reviews](screenshots/specialist-reviews.png)

</details>

### Evaluation and integration tests

The test screenshots show an earlier run. Use the latest CI run for current counts.

![Earlier automated test run](screenshots/automated-tests.png)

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
│   ├── ontology.py      # RDF validation and SPARQL lookup
│   ├── retrieval.py      # TF-IDF / semantic retrieval
│   ├── guardrails.py     # heuristic checks and redaction
│   ├── qa.py             # test proposals and runner
│   ├── store.py          # SQLite incident history
│   ├── observability.py  # metadata trace export
│   ├── mcp_server.py     # MCP tools
│   └── api.py            # FastAPI service
├── knowledge/           # fictional manuals and sensors.ttl
├── docs/                # knowledge placement decisions
├── static/              # browser interface
├── scripts/             # evaluation scripts, baseline, gates and smoke tests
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

See [UPGRADE.md](UPGRADE.md) for the original advanced feature setup.
