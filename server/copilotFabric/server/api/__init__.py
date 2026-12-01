"""API layer with lazy, config-driven resource accessors.

Importing this package performs no I/O and opens no connections: SSH,
MySQL and SQLAlchemy engine objects are created on first use.
"""
from copilotFabric.server.config import load_config

_config_parameters = None
_ssh_client = None
_mysql_connection = None
_engine = None


def get_config_parameters():
    """Return the merged configuration dict."""
    global _config_parameters
    if _config_parameters is None:
        _config_parameters = load_config()
    return _config_parameters


def get_ssh_client():
    """Return the shared paramiko SSH client (connected on first use)."""
    global _ssh_client
    if _ssh_client is None:
        from Benchmark_Deploy_Tool.initialize import ssh_connect
        ssh_cfg = get_config_parameters()['SSH']
        _ssh_client = ssh_connect(ssh_cfg['Host'], ssh_cfg['Port'],
                                  ssh_cfg['Username'], ssh_cfg['Password'])
    return _ssh_client


def get_mysql_connection():
    """Return the shared pymysql connection (connected on first use)."""
    global _mysql_connection, _engine
    if _mysql_connection is None:
        from model.initialize import mysql_connect
        db_cfg = get_config_parameters()['Database']['Mysql']
        _mysql_connection, _engine = mysql_connect(
            db_cfg['Host'], db_cfg['Port'], db_cfg['User'],
            db_cfg['Password'], db_cfg['Database'])
    return _mysql_connection


def get_engine():
    """Return the shared SQLAlchemy engine (created on first use)."""
    get_mysql_connection()
    return _engine
