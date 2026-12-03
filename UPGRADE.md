# SentriForge AI 1.1 — advanced integration guide

## Upgrade without replacing your secrets or incident history

Stop Uvicorn with Ctrl+C. From the root of your existing project, back up your source and then extract the upgrade archive **into the existing project root**. The patch archive contains changed files only, no enclosing directory, .env, .venv, runtime, or Git history. The full archive is an alternative for clean installs. Review your local changes before overwriting files.

```bash
source .venv/bin/activate
uv pip install -r requirements-advanced.txt
python -m pytest -q
python -m scripts.evaluate
python -m scripts.mcp_smoke
```

The advanced graph tests use mock providers, not a real Groq key. Core tests explicitly isolate settings and use TF-IDF. The evaluation command uses your configured retrieval backend. The MCP smoke test starts an actual stdio server with TF-IDF and invokes all three tools. Core build verification: 22 tests passed, 2 skipped (LangGraph unavailable). If the advanced install succeeds, expect 24 tests to run, not a guaranteed pass. A live test is still necessary.

## Enable the graph

Add these settings to your existing `.env` (do not overwrite the API key):

```dotenv
SENTRIFORGE_ORCHESTRATION=langgraph
GROQ_MAX_COMPLETION_TOKENS=4096
LANGSMITH_TRACING=false
SENTRIFORGE_LANGSMITH=false
```

Keep `RETRIEVAL_BACKEND=semantic` if already installed. Run:

```bash
python -m uvicorn sentriforge.api:app --host 127.0.0.1 --port 8000
```

Select **Groq live tool calling** and run a mixed investigation. Check the report JSON for `orchestration: langgraph`, `mode: groq_tool_calling`, successful diagnostic and QA nodes in `graph_trace`, `specialist_reviews_unverified` with both reviewers, and `faithfulness_judge.verdict` other than `not_evaluated`. A judge can return unsupported/partially_supported: that's a meaningful finding, not a crash. An error node is not a successful integration. The supervisor duration is `duration_ms`; graph processing time is included in `total_duration_ms`. Test both approval and rejection again.

The graph calls the existing supervisor then two independently prompted reviewers, then a judge. This adds three provider requests and can increase latency and token use. It is not a fleet of independently tool-calling agents. The judge is advisory, not a guarantee of truth. There is no arbitrary test execution. The API approval gate remains authoritative and persists decisions to SQLite; it is not LangGraph interrupt/checkpoint persistence. The judge has no access to real equipment. If graph mode fails, change `SENTRIFORGE_ORCHESTRATION=direct` and restart to preserve the original verified workflow.

## Live LLM evaluation

```bash
python -m scripts.judge_eval
```

Four labelled synthetic calibration examples test supported statements and invented claims. Output is written to `runtime/judge-evaluation.json`. Report actual results; these are not a broad benchmark. Provider availability, model JSON-mode support and API quota are required. If the judge errors, the graph reports `not_evaluated` rather than fabricating a score.

## MCP

```bash
python -m scripts.mcp_smoke
```

Expect a listing and results for `analyze_scenario`, `search_manuals`, `propose_tests`. The external MCP client can call them. The internal supervisor uses Python tools directly, not MCP transport. Server start alone does not verify MCP.

## Optional LangSmith tracing

Get a key at https://smith.langchain.com/ and set:

```dotenv
SENTRIFORGE_LANGSMITH=true
LANGSMITH_API_KEY=your_key
LANGSMITH_PROJECT=sentriforge-ai
LANGSMITH_TRACING=false
```

Restart and run a synthetic investigation. Check `telemetry_export` in the immediate response; `submitted` means the client completed its export call, then verify the run appears in the LangSmith project. Only timing, tool names/status, orchestration mode and graph node metadata are explicitly exported; keep automatic LangSmith tracing off to avoid sending raw prompts and reports. Telemetry is disabled by default. Never send real incident data or credentials. Local traces are always available. External export requires the network and valid credentials; it was not verified in the build environment.

## Docker (if installed)

```bash
docker build --build-arg ADVANCED=true -t sentriforge-ai:1.1 .
docker run --rm -p 127.0.0.1:8001:8000 --env-file .env -e RETRIEVAL_BACKEND=tfidf -e SENTRIFORGE_DB=/app/runtime/incidents.db sentriforge-ai:1.1
```

In another terminal: `curl --fail http://127.0.0.1:8001/api/health`. Run an offline investigation in the container dashboard. The image does not include the semantic embedding stack. GitHub Actions also runs tests, MCP smoke, evaluations and a container smoke test after you push. A green CI run verifies those tasks on the runner; it does not verify remote Groq or LangSmith.

## Limitations and resume claims

This is an AI-assisted portfolio prototype using synthetic data, not a deployed industrial control system. The original core was verified in the build environment and v1 by the user; v1.1 tests passed except for the skipped dependency-specific tests. Live reviewer/judge, LangGraph, MCP transport, LangSmith export and Docker were not runtime-tested in the upgrade environment. Do not claim these as working until you verify each. Regex guardrails and an advisory judge are not comprehensive security or factuality assurance. No authentication or production authorization: use localhost only. No Deep Agents or autonomous multi-tool specialist subagents are included.
