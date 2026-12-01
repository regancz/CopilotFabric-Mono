import importlib

from tests.fakes import FakeSSH

PEER_COUNT_CMD = "docker ps -a --filter 'name=^peer' --format '{{.Names}}' | wc -l"


def _client():
    return importlib.import_module("copilotFabric.server.main").app.test_client()


def test_dashboard_mock_mode_returns_sample_counts(monkeypatch):
    dash = importlib.import_module("copilotFabric.server.api.dashboard")
    monkeypatch.setattr(dash, "get_run_mode", lambda: "mock")
    resp = _client().get("/api/dashboard/count/peer")
    body = resp.get_json()
    assert body["code"] == 20000
    assert body["data"]["count"] == 4  # canned sample value


def test_dashboard_real_mode_queries_via_ssh(monkeypatch):
    dash = importlib.import_module("copilotFabric.server.api.dashboard")
    fake = FakeSSH(responses={PEER_COUNT_CMD: "2\n"})
    monkeypatch.setattr(dash, "get_run_mode", lambda: "real")
    monkeypatch.setattr(dash, "get_ssh_client", lambda: fake)
    resp = _client().get("/api/dashboard/count/peer")
    assert "2" in resp.get_data(as_text=True)
    assert fake.commands == [PEER_COUNT_CMD]


def test_optimize_endpoints_invoke_flows(monkeypatch):
    opt = importlib.import_module("copilotFabric.server.api.optimize")
    calls = []
    monkeypatch.setattr(opt, "get_run_mode", lambda: "real")
    monkeypatch.setattr(opt, "get_ssh_client", lambda: object())
    monkeypatch.setattr(opt, "get_mysql_connection", lambda: object())
    monkeypatch.setattr(opt, "get_config_parameters", lambda: {})
    monkeypatch.setattr(opt, "run_fabric",
                        lambda *a, **k: calls.append("fabricBenchmark"))
    monkeypatch.setattr(opt, "bpnn_predict_model",
                        lambda *a, **k: calls.append("bpnnPrediction"))
    monkeypatch.setattr(opt, "baseline_predict_model",
                        lambda *a, **k: calls.append("baselinePrediction"))
    monkeypatch.setattr(opt, "aspsa_maximize",
                        lambda *a, **k: calls.append("aspsaOptimize"))
    monkeypatch.setattr(opt, "moaspsa_minimize",
                        lambda *a, **k: calls.append("moaspsaOptimize"))
    monkeypatch.setattr(opt, "mopso_maximize",
                        lambda *a, **k: calls.append("mopsoOptimize") or {})
    client = _client()
    for endpoint in ("fabricBenchmark", "bpnnPrediction", "baselinePrediction",
                     "aspsaOptimize", "moaspsaOptimize", "mopsoOptimize"):
        resp = client.post(f"/api/optimize/model/{endpoint}")
        assert resp.get_json()["code"] == 20000
    assert calls == ["fabricBenchmark", "bpnnPrediction", "baselinePrediction",
                     "aspsaOptimize", "moaspsaOptimize", "mopsoOptimize"]
