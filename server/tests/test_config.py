from pathlib import Path

from copilotFabric.server.config import get_run_mode, load_config

EXAMPLE = Path(__file__).resolve().parents[1] / "Benchmark_Deploy_Tool" / "config.example.yaml"


def test_load_config_reads_example_schema():
    cfg = load_config(str(EXAMPLE))
    for section in ("SSH", "Database", "MinIO", "Nacos", "Logging", "Models", "Run"):
        assert section in cfg, f"missing section {section}"
    assert "Host" in cfg["SSH"] and "Password" in cfg["SSH"]
    assert "Mysql" in cfg["Database"]
    assert "Dir" in cfg["Logging"] and "Dir" in cfg["Models"]


def test_env_overrides_nested_values():
    cfg = load_config(str(EXAMPLE), env={"COPILOTFABRIC_SSH__PASSWORD": "o2-override"})
    assert cfg["SSH"]["Password"] == "o2-override"


def test_run_mode_defaults_real_and_env_switches_mock(monkeypatch):
    monkeypatch.setenv("COPILOTFABRIC_CONFIG", str(EXAMPLE))
    monkeypatch.delenv("COPILOTFABRIC_RUN__MODE", raising=False)
    assert get_run_mode() == "real"
    monkeypatch.setenv("COPILOTFABRIC_RUN__MODE", "mock")
    assert get_run_mode() == "mock"


def test_env_override_keeps_numeric_password_string():
    cfg = load_config(str(EXAMPLE), env={
        "COPILOTFABRIC_SSH__PASSWORD": "123456",
        "COPILOTFABRIC_SSH__PORT": "2222",
    })
    assert cfg["SSH"]["Password"] == "123456"
    assert isinstance(cfg["SSH"]["Password"], str), "passwords must stay strings"
    assert cfg["SSH"]["Port"] == 2222 and isinstance(cfg["SSH"]["Port"], int)
