from unittest.mock import MagicMock

import pytest
import requests

from app import create_app
from services.ai_service import AiService, AiServiceError


@pytest.fixture
def ai_config():
    return {"OLLAMA_URL": "http://127.0.0.1:11434", "OLLAMA_MODEL": "qwen3:1.7b"}


@pytest.fixture
def local_session(monkeypatch):
    session = MagicMock()
    session.__enter__.return_value = session
    monkeypatch.setattr("services.ai_service.requests.Session", lambda: session)
    session.post.return_value.status_code = 200
    session.post.return_value.json.return_value = {"message": {"content": "Investigate TP-2048."}}
    return session


def test_answer_uses_local_context_and_disables_proxies(ai_config, local_session):
    records = [{"id": "TP-2048", "title": "Credential stuffing campaign"}]
    assert AiService(ai_config).generate("What is critical?", records) == "Investigate TP-2048."
    assert local_session.trust_env is False
    args, kwargs = local_session.post.call_args
    assert args[0] == "http://127.0.0.1:11434/api/chat"
    assert kwargs["allow_redirects"] is False
    body = kwargs["json"]
    assert body["stream"] is False
    assert body["think"] is False
    assert "Credential stuffing campaign" in body["messages"][0]["content"]
    assert "asset database is unavailable" in body["messages"][0]["content"]
    assert body["messages"][1]["content"] == "What is critical?"


@pytest.mark.parametrize("url", ["https://api.example.com", "http://192.168.1.5:11434",
                                 "http://127.0.0.1:11434/proxy", "http://user:pass@localhost:11434"])
def test_remote_or_redirecting_endpoints_rejected(ai_config, url):
    ai_config["OLLAMA_URL"] = url
    with pytest.raises(AiServiceError, match="local HTTP"):
        AiService(ai_config)


def test_cloud_model_rejected(ai_config):
    ai_config["OLLAMA_MODEL"] = "example:cloud"
    with pytest.raises(AiServiceError, match="locally downloaded"):
        AiService(ai_config)


def test_context_selection_preserves_all_matching_records():
    records = [{"id": "TP-2048", "severity": "Critical"},
               {"id": "TP-2047", "severity": "High"},
               {"id": "TP-2043", "severity": "Critical"}]
    assert AiService.select_threats("Which CRITICAL threats?", records) == [records[0], records[2]]
    assert AiService.select_threats("Explain tp-2047", records) == [records[1]]
    assert AiService.select_threats("Explain TP-9999", records) == []
    assert AiService.select_threats("Compare TP-2048 and TP-2047", records) == records[:2]
    assert AiService.select_threats("What is phishing?", records) == records


@pytest.mark.parametrize("exception, message", [(requests.ConnectionError(), "not running"),
                                                (requests.Timeout(), "too long")])
def test_connection_failures_are_actionable(ai_config, local_session, exception, message):
    local_session.post.side_effect = exception
    with pytest.raises(AiServiceError, match=message):
        AiService(ai_config).generate("Explain phishing", [])


@pytest.mark.parametrize("status, message", [(404, "not installed"), (500, "could not answer"),
                                           (302, "could not answer")])
def test_http_errors_and_redirects(ai_config, local_session, status, message):
    local_session.post.return_value.status_code = status
    with pytest.raises(AiServiceError, match=message):
        AiService(ai_config).generate("Explain phishing", [])


@pytest.mark.parametrize("payload", [{}, {"message": {"content": " "}}, {"message": None}, []])
def test_bad_answers_are_handled(ai_config, local_session, payload):
    local_session.post.return_value.json.return_value = payload
    with pytest.raises(AiServiceError):
        AiService(ai_config).generate("Explain phishing", [])


def test_invalid_json_is_handled(ai_config, local_session):
    local_session.post.return_value.json.side_effect = ValueError("Invalid JSON")
    with pytest.raises(AiServiceError, match="unreadable response"):
        AiService(ai_config).generate("Explain phishing", [])


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_question_page_does_not_need_database_or_model(client, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Must not connect on GET")
    monkeypatch.setattr("routes.main.AssetService", forbidden)
    monkeypatch.setattr("routes.main.AiService", forbidden)
    assert client.get("/ask").status_code == 200
    assert b'Ask Threat Pulse' in client.get("/").data


@pytest.mark.parametrize("question", ["", "   ", "x" * 2001])
def test_invalid_question_never_calls_model(client, monkeypatch, question):
    def forbidden(*args, **kwargs):
        raise AssertionError("Must validate before inference")
    monkeypatch.setattr("routes.main.AiService", forbidden)
    assert client.post("/ask", data={"question": question}).status_code == 400


def test_answer_and_question_are_html_escaped(client, monkeypatch):
    monkeypatch.setattr("routes.main.AiService.generate", lambda *args: '<script>alert("answer")</script>')
    response = client.post("/ask", data={"question": "<script>alert('question')</script>"})
    assert response.status_code == 200
    assert b'&lt;script&gt;' in response.data
    assert b'<script>alert' not in response.data


def test_offline_model_shows_help(client, monkeypatch):
    def offline(*args):
        raise AiServiceError("Ollama is not running.")
    monkeypatch.setattr("routes.main.AiService.generate", offline)
    response = client.post("/ask", data={"question": "Explain TP-2048"})
    assert response.status_code == 503
    assert b"Ollama is not running" in response.data


def test_missing_threat_file_shows_error_without_inference(client, monkeypatch):
    def missing(*args):
        raise FileNotFoundError("No threat file")
    monkeypatch.setattr("routes.main.SearchService.load_threats", missing)
    response = client.post("/ask", data={"question": "Explain TP-2048"})
    assert response.status_code == 503
    assert b"local threat records could not be loaded" in response.data
