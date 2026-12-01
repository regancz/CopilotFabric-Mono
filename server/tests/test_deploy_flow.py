import importlib
from pathlib import Path

from tests.fakes import FakeSSH, SqliteCompatConnection

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "caliper_report.html"
EXAMPLE_CONFIG = Path(__file__).resolve().parents[1] / "Benchmark_Deploy_Tool" / "config.example.yaml"


def test_deploy_fabric_and_log_issues_commands_via_ssh(tmp_path, monkeypatch):
    from Benchmark_Deploy_Tool.deploy_fabric import deploy_fabric_and_log

    monkeypatch.setenv("COPILOTFABRIC_LOGGING__DIR", str(tmp_path))
    fake = FakeSSH()
    deploy_fabric_and_log(fake, "simple")
    assert fake.commands, "expected ssh commands to be issued"
    joined = "\n".join(fake.commands)
    assert "network.sh up createChannel" in joined
    assert "deployCC -ccn simple" in joined


def test_get_metrics_parses_caliper_fixture():
    from Benchmark_Deploy_Tool.storage import get_metrics

    html = FIXTURE.read_text()
    fake = FakeSSH(responses={"cat /home/<user>/Project/Blockchain/report.html": html})
    db = SqliteCompatConnection()
    get_metrics(db, fake, "cfg-1", "perf-1")
    count = db.execute("SELECT COUNT(*) FROM performance_metric_spsa").fetchone()[0]
    assert count > 0, "expected metric rows parsed from the caliper report"


def test_dry_run_prints_without_connecting(capsys, monkeypatch):
    main_mod = importlib.import_module("Benchmark_Deploy_Tool.main")
    fake = FakeSSH()
    monkeypatch.setattr(main_mod.initialize, "ssh_connect", lambda *a, **k: fake)
    monkeypatch.setattr(main_mod.initialize, "mysql_connect", lambda *a, **k: (object(), object()))
    rc = main_mod.main(["--dry-run", "--config", str(EXAMPLE_CONFIG)])
    assert rc == 0
    assert fake.commands == [], "dry-run must not execute any command"
    assert "network.sh" in capsys.readouterr().out
