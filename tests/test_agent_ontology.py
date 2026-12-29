import json

from sentriforge.agent import Investigator
from sentriforge.schemas import InvestigateRequest
from sentriforge.store import Store


def test_agent_ontology_tool(monkeypatch, tmp_path):

    monkeypatch.setenv("GROQ_API_KEY", "fake-test-key")
    monkeypatch.setenv("RETRIEVAL_BACKEND", "tfidf")

    calls = []

    def mock_llm(messages):

        calls.append(list(messages))

        if len(calls) == 1:
            return {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_001",
                        "type": "function",
                        "function": {
                            "name": "lookup_alarm",
                            "arguments": json.dumps({
                                "sensor": "latency"
                            })
                        }
                    }
                ],
                "_finish_reason": "tool_calls",
                "_usage": {}
            }

        return {
            "role": "assistant",
            "content": "The latency sensor monitors the network.",
            "_finish_reason": "stop",
            "_usage": {}
        }

    store = Store(tmp_path / "test.db")

    agent = Investigator(store, provider=mock_llm)

    request = InvestigateRequest(
        scenario="network",
        mode="auto",
        query="Which component does the latency sensor monitor?"
    )

    result = agent.investigate(request)

    assert result["status"] == "completed"

    assert result["fallback"] is None

    assert any(
        entry["tool"] == "lookup_alarm"
        and entry["status"] == "ok"
        for entry in result["trace"]
    )

    assert len(calls) >= 2

    tool_response = next(
        message for message in calls[1]
        if message.get("role") == "tool"
        and message.get("tool_call_id") == "call_001"
    )

    data = json.loads(tool_response["content"])

    assert data["component"] == "Network"
    assert data["alarm"] == "CommunicationsWarning"