"""Configuration loading for the CopilotFabric server.

Resolution order for ``load_config(path)``:

1. explicit ``path`` argument
2. ``$COPILOTFABRIC_CONFIG``
3. ``Benchmark_Deploy_Tool/config.yaml`` (real, git-ignored)
4. ``Benchmark_Deploy_Tool/config.example.yaml``

Environment overrides use ``COPILOTFABRIC_<SECTION>__<KEY>`` — uppercase,
double underscore between levels, matched case-insensitively against the
YAML keys, e.g. ``COPILOTFABRIC_SSH__PASSWORD`` or
``COPILOTFABRIC_DATABASE__MYSQL__HOST``.
"""
import os
from pathlib import Path

import yaml

_PREFIX = "COPILOTFABRIC_"
_DEFAULT_CANDIDATES = (
    "Benchmark_Deploy_Tool/config.yaml",
    "Benchmark_Deploy_Tool/config.example.yaml",
)


def _resolve_path(path):
    if path:
        return Path(path)
    env_path = os.environ.get("COPILOTFABRIC_CONFIG")
    if env_path:
        return Path(env_path)
    for candidate in _DEFAULT_CANDIDATES:
        candidate_path = Path(candidate)
        if candidate_path.is_file():
            return candidate_path
    raise FileNotFoundError(
        f"no config file found; looked for {_DEFAULT_CANDIDATES} "
        "(set COPILOTFABRIC_CONFIG or copy config.example.yaml to config.yaml)"
    )


def _coerce(value):
    if isinstance(value, str):
        lowered = value.lower()
        if lowered in ("true", "false"):
            return lowered == "true"
        for cast in (int, float):
            try:
                return cast(value)
            except ValueError:
                pass
    return value


def _apply_env_overrides(config, env):
    for name, value in env.items():
        if not name.startswith(_PREFIX):
            continue
        node = config
        segments = name[len(_PREFIX):].split("__")
        for segment in segments[:-1]:
            key = _match_key(node, segment)
            if key is None:
                key = segment
                node[key] = {}
            node = node[key]
        node[_match_key(node, segments[-1]) or segments[-1]] = _coerce(value)


def _match_key(node, segment):
    if isinstance(node, dict):
        for key in node:
            if key.lower() == segment.lower():
                return key
    return None


def load_config(path=None, env=None):
    """Load the YAML config, applying COPILOTFABRIC_* env overrides."""
    config_path = _resolve_path(path)
    with open(config_path, "rb") as file:
        config = yaml.safe_load(file) or {}
    if env is None:
        env = os.environ
    _apply_env_overrides(config, env)
    return config


def get_run_mode(config=None):
    """Return "real" or "mock" (env COPILOTFABRIC_RUN__MODE wins over Run.Mode)."""
    env_mode = os.environ.get("COPILOTFABRIC_RUN__MODE")
    if env_mode:
        return env_mode.lower()
    if config is None:
        config = load_config()
    return str(config.get("Run", {}).get("Mode", "real")).lower()
