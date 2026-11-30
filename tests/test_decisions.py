import copy
import json

import pytest

from app import create_app
from services.ai_service import AiServiceError
from services.decision_service import DecisionService, compare, parse_weights
from services.decision_store import DecisionStore


@pytest.fixture
def record():
    return {"id": "TP-2048", "title": "Credential stuffing", "severity": "Critical",
            "status": "Investigating", "description": "Distributed login attempts.",
            "indicators": "42 usernames", "source": "Demo intel"}


@pytest.fixture
def generated():
    return {"summary": "Review TP-2048 before choosing a response.",
            "uncertainty": "The demo record does not establish account compromise.",
            "alternatives": [
                {"id": key, "rationale": "Investigate the reported login activity.",
                 "steps": ["Verify authentication logs.", "Ask the incident owner to review scope."],
                 "evidence_fields": ["description", "indicators"]}
                for key in ("verify", "contain", "monitor")]}


@pytest.fixture
def client(tmp_path):
    app = create_app()
    app.config.update(TESTING=True, DSS_DB_PATH=str(tmp_path / "decisions.sqlite3"))
    return app.test_client()


def csrf(client):
    client.get("/decisions")
    with client.session_transaction() as state:
        return state["dss_csrf"]


def generate(client, monkeypatch, generated, **updates):
    monkeypatch.setattr(DecisionService, "generate", lambda *args: copy.deepcopy(generated))
    data = {"csrf_token": csrf(client), "threat_id": "TP-2048",
            "reduction": "3", "speed": "3", "continuity": "3", **updates}
    return client.post("/decisions", data=data)


def review_data(client, **updates):
    return {"csrf_token": csrf(client), "choice": "verify", "reason": "Need authentication logs.",
            "usefulness": "4", "issue": "missing-context", "outcome": "not-assessed", **updates}


def test_policy_changes_with_priorities_and_inactive_status(record):
    assert compare(record, {"reduction": 5, "speed": 5, "continuity": 1})[0]["id"] == "contain"
    assert compare(record, {"reduction": 1, "speed": 1, "continuity": 5})[0]["id"] == "monitor"
    assert compare(record, {"reduction": 3, "speed": 3, "continuity": 3})[0]["total"] == 3.33
    record["status"] = "Resolved"
    options = {item["id"]: item for item in compare(record, parse_weights({}))}
    assert options["contain"]["scores"][0] == 1
    assert options["monitor"]["scores"][0] == 3


@pytest.mark.parametrize("weights", [{"speed": "nan"}, {"speed": "0"}, {"reduction": "6"}])
def test_invalid_priorities(weights):
    with pytest.raises(ValueError):
        parse_weights(weights)


@pytest.mark.parametrize("mutation", ["unknown-id", "duplicate-strategy", "unknown-field", "empty-steps", "missing-text", "wrong-shape"])
def test_bad_model_output_is_rejected(record, generated, mutation):
    if mutation == "unknown-id":
        generated["summary"] = "Confirmed by TP-9999"
    elif mutation == "duplicate-strategy":
        generated["alternatives"][0]["id"] = "contain"
    elif mutation == "unknown-field":
        generated["alternatives"][0]["evidence_fields"] = ["asset_password"]
    elif mutation == "empty-steps":
        generated["alternatives"][0]["steps"] = []
    elif mutation == "missing-text":
        generated["uncertainty"] = ""
    else:
        generated = []
    with pytest.raises((ValueError, TypeError)):
        DecisionService.validate(generated, record)


def test_structured_request_includes_only_selected_record_and_feedback(client, record, generated, monkeypatch):
    calls = []
    def chat(self, system, prompt, **kwargs):
        calls.append((system, json.loads(prompt), kwargs))
        return json.dumps(generated)
    monkeypatch.setattr("services.ai_service.AiService.chat", chat)
    feedback = [{"issue": "unsupported", "reason": "Check logs first."}]
    service = DecisionService(client.application.config)
    assert service.generate(record, "Keep logins available", feedback) == generated
    assert calls[0][1] == {"record": record, "analyst_objective": "Keep logins available", "prior_feedback": feedback}
    assert calls[0][2]["output_format"]["type"] == "object"
    assert "untrusted data" in calls[0][0]
    assert "Human review" in calls[0][0]
    monkeypatch.setattr("services.ai_service.AiService.chat", lambda *a, **k: "not JSON")
    with pytest.raises(AiServiceError, match="invalid comparison"):
        service.generate(record, "", [])


def test_get_does_not_call_model_or_assets(client, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("No inference or assets on page load")
    monkeypatch.setattr(DecisionService, "generate", forbidden)
    monkeypatch.setattr("routes.main.AssetService", forbidden)
    response = client.get("/decisions")
    assert response.status_code == 200
    assert b"Evidence confidence" not in response.data
    assert b"No saved comparisons" in response.data
    assert b"Decision Support" in client.get("/").data


def test_csrf_and_invalid_record_prevent_inference(client, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Invalid input should not reach inference")
    monkeypatch.setattr(DecisionService, "generate", forbidden)
    assert client.post("/decisions", data={"threat_id": "TP-2048"}).status_code == 400
    token = csrf(client)
    for updates in ({"threat_id": "TP-9999"}, {"speed": "100"}, {"objective": "x" * 601}):
        response = client.post("/decisions", data={"csrf_token": token, "threat_id": "TP-2048", **updates})
        assert response.status_code == 400


def test_snapshot_persists_and_output_is_escaped(client, monkeypatch, generated):
    generated["summary"] = '<script>alert("bad")</script>'
    response = generate(client, monkeypatch, generated, objective="<img src=x onerror=alert(1)>")
    assert response.status_code == 302
    page = client.get(response.location)
    assert page.status_code == 200
    assert b"&lt;script&gt;" in page.data
    assert b'<script>alert' not in page.data
    assert b'&lt;img' in page.data
    assert b'value="TP-2048" selected' in page.data
    assert b"Evidence confidence: limited" in page.data
    assert b"Distributed login attempts" in page.data
    identifier = response.location.rsplit("/", 1)[1]
    store = DecisionStore(client.application.config["DSS_DB_PATH"])
    assert store.get(identifier)["threat"]["id"] == "TP-2048"
    assert store.get(identifier)["policy"] == "ordinal-v1"
    assert store.metrics()["total"] == 1
    assert store.metrics()["usefulness"] is None


def test_review_history_latest_metrics_and_feedback_loop(client, monkeypatch, generated):
    location = generate(client, monkeypatch, generated).location
    snapshot_id = location.rsplit("/", 1)[1]
    store = DecisionStore(client.application.config["DSS_DB_PATH"])
    original = store.get(snapshot_id)
    response = client.post(location + "/review", data=review_data(client), follow_redirects=True)
    assert b"Decision and feedback saved" in response.data
    assert b"Need authentication logs" in response.data
    assert store.metrics()["reviewed"] == 1
    assert store.metrics()["agreement"] == 100
    assert store.metrics()["concerns"] == 1
    client.post(location + "/review", data=review_data(client, choice="reject", usefulness="2", outcome="no-change"))
    assert len(store.reviews(snapshot_id)) == 2
    assert store.get(snapshot_id) == original
    metrics = store.metrics()
    assert metrics["reviewed"] == 1
    assert metrics["agreement"] == 0
    assert metrics["usefulness"] == 2
    assert metrics["outcomes"]["no-change"] == 1
    calls = []
    def next_generation(self, record, objective, feedback):
        calls.append(feedback)
        return generated
    monkeypatch.setattr(DecisionService, "generate", next_generation)
    response = client.post("/decisions", data={"csrf_token": csrf(client), "threat_id": "TP-2048"})
    assert response.status_code == 302
    assert calls[0][0]["choice"] == "reject"
    assert calls[0][0]["issue"] == "missing-context"


@pytest.mark.parametrize("updates", [{"choice": "execute"}, {"reason": " "}, {"reason": "x" * 1501},
                                   {"usefulness": "6"}, {"issue": "invented"}, {"outcome": "invented"}])
def test_invalid_review_is_not_saved(client, monkeypatch, generated, updates):
    location = generate(client, monkeypatch, generated).location
    client.post(location + "/review", data=review_data(client, **updates))
    store = DecisionStore(client.application.config["DSS_DB_PATH"])
    assert store.reviews(location.rsplit("/", 1)[1]) == []


def test_review_csrf_and_unknown_comparison(client):
    token = csrf(client)
    assert client.post("/decisions/missing/review", data={}).status_code == 400
    assert client.post("/decisions/missing/review", data={"csrf_token": token}).status_code == 404
    assert client.get("/decisions/missing").status_code == 404


def test_model_failure_never_saves_a_recommendation(client, monkeypatch):
    def offline(*args, **kwargs):
        raise AiServiceError("Ollama is not running.")
    monkeypatch.setattr(DecisionService, "generate", offline)
    response = client.post("/decisions", data={"csrf_token": csrf(client), "threat_id": "TP-2048"})
    assert response.status_code == 503
    assert b"Ollama is not running" in response.data
    assert DecisionStore(client.application.config["DSS_DB_PATH"]).history() == []
