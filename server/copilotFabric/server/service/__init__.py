"""Service layer with lazy, config-driven accessors.

Importing this package performs no I/O: logger, MinIO client and the
prediction model config are created on first use.
"""
import logging
import os
from pathlib import Path

from minio import Minio

from copilotFabric.server.config import load_config

_logger = None
_minio_client = None
_model_config = None


def get_logger():
    """Return the shared file logger, creating it under Logging.Dir on first use."""
    global _logger
    if _logger is None:
        log_dir = load_config().get("Logging", {}).get("Dir", "./logs")
        os.makedirs(log_dir, exist_ok=True)
        logger = logging.getLogger("model_service")
        file_handler = logging.FileHandler(os.path.join(log_dir, "CopilotFabric.log"))
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        _logger = logger
    return _logger


def get_minio_client():
    """Return the shared MinIO client, configured via the MinIO config section."""
    global _minio_client
    if _minio_client is None:
        minio_cfg = load_config().get("MinIO", {})
        _minio_client = Minio(
            minio_cfg.get("Endpoint", ""),
            access_key=minio_cfg.get("AccessKey", ""),
            secret_key=minio_cfg.get("SecretKey", ""),
            secure=minio_cfg.get("Secure", False),
        )
    return _minio_client


def get_model_config():
    """Return the prediction model config (copilotFabric/server/model_config.yaml)."""
    global _model_config
    if _model_config is None:
        from model.initialize import read_yaml_config
        config_path = Path(__file__).resolve().parents[1] / "model_config.yaml"
        _model_config = read_yaml_config(str(config_path))
    return _model_config
