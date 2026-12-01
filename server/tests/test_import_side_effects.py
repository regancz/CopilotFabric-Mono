import importlib
import sys

TARGETS = [
    "copilotFabric.server.api",
    "copilotFabric.server.service",
    "model.aspsa.optimizer",
    "model.moo.test_ngsa2_2target",
    "model.mopso.Mopso",
    "model.aspsa.test_query_metric",
    "copilotFabric.server.main",
]

PREFIXES = ("copilotFabric", "model", "Model", "Benchmark_Deploy_Tool")


def _pop_modules():
    for name in list(sys.modules):
        if any(name == p or name.startswith(p + ".") for p in PREFIXES):
            sys.modules.pop(name)


def test_importing_modules_does_not_connect(monkeypatch):
    import minio
    import paramiko
    import pymysql
    import sqlalchemy

    def boom(*args, **kwargs):
        raise AssertionError("import-time connection attempted")

    monkeypatch.setattr(paramiko, "SSHClient", boom)
    monkeypatch.setattr(minio, "Minio", boom)
    monkeypatch.setattr(pymysql, "connect", boom)
    monkeypatch.setattr(sqlalchemy, "create_engine", boom)

    _pop_modules()
    for target in TARGETS:
        importlib.import_module(target)
