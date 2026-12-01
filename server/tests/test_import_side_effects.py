"""Importing project modules must never touch the network or open
connections. The probe runs in a fresh subprocess so it cannot leave
stale module objects behind for other test files."""

import subprocess
import sys
from pathlib import Path

TARGETS = [
    "copilotFabric.server.api",
    "copilotFabric.server.service",
    "model.aspsa.optimizer",
    "model.moo.test_ngsa2_2target",
    "model.mopso.Mopso",
    "model.aspsa.test_query_metric",
    "copilotFabric.server.main",
]

PROBE = """
import importlib
import minio
import paramiko
import pymysql
import sqlalchemy

def boom(*args, **kwargs):
    raise AssertionError("import-time connection attempted")

paramiko.SSHClient = boom
minio.Minio = boom
pymysql.connect = boom
sqlalchemy.create_engine = boom

for target in TARGETS:
    importlib.import_module(target)
"""


def test_importing_modules_does_not_connect():
    server_root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, "-c", PROBE.replace("TARGETS", repr(TARGETS))],
        cwd=str(server_root), capture_output=True, text=True)
    assert result.returncode == 0, f"import side effect detected:\n{result.stderr}"
