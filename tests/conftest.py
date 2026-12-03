import pytest
from sentriforge.retrieval import get_kb

@pytest.fixture(autouse=True)
def isolated_test_settings(monkeypatch):
    monkeypatch.setenv('RETRIEVAL_BACKEND','tfidf')
    monkeypatch.setenv('SENTRIFORGE_ORCHESTRATION','direct')
    monkeypatch.setenv('SENTRIFORGE_LANGSMITH','false')
    monkeypatch.setenv('LANGSMITH_TRACING','false')
    monkeypatch.delenv('GROQ_API_KEY',raising=False)
    get_kb.cache_clear()
    yield
    get_kb.cache_clear()
