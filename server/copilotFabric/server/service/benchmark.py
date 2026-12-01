"""Benchmark evaluators for the tuning flows.

A real benchmark round-trips through deploy + Caliper + metric collection
and is far too heavy for routine verification. ``SyntheticBenchmark`` is a
deterministic analytic response surface that lets every tuning loop run
end-to-end in "mock" mode without any infrastructure.
"""
import numpy as np

from copilotFabric.server.config import get_run_mode


class SyntheticBenchmark:
    """Quadratic response surface, maximized at the midpoint of ``low``/``high``.

    score = 100 - sum((params - mid)^2 * w) + N(0, noise),  w = linspace(1, 2, n)
    ``mid`` is ``(low + high) / 2`` when bounds are given, else 0. ``rho`` is
    accepted for signature compatibility with the real evaluators and ignored.
    """

    def __init__(self, seed=42, noise=0.0, low=None, high=None):
        self._rng = np.random.default_rng(seed)
        self._noise = noise
        self._low = None if low is None else np.asarray(low, dtype=float)
        self._high = None if high is None else np.asarray(high, dtype=float)

    def __call__(self, params, rho=1.0):
        params = np.asarray(params, dtype=float).reshape(-1)
        if self._low is None:
            mid = np.zeros_like(params)
        else:
            mid = (self._low + self._high) / 2.0
        w = np.linspace(1.0, 2.0, params.shape[0])
        score = 100.0 - float(np.sum((params - mid) ** 2 * w))
        return score + float(self._rng.normal(0.0, self._noise))


class SyntheticRegressor:
    """Regressor stand-in with a constant, deterministic prediction."""

    def __init__(self, value):
        self._value = float(value)

    def predict(self, X):
        X = np.asarray(X)
        n = X.shape[0] if X.ndim > 1 else 1
        return np.full(n, self._value)


def synthetic_model_provider(seed=42):
    """Return ``provider(name) -> SyntheticRegressor``, deterministic per name."""
    def _provider(name):
        value = 1.0 + ((sum(map(ord, str(name))) + seed) % 90) / 10.0
        return SyntheticRegressor(value)
    return _provider


def resolve_evaluator(mode=None):
    """Return the evaluator callable ``f(params, rho) -> float`` for a run mode.

    - ``"mock"``: the synthetic surface — no infrastructure needed.
    - ``"real"``: closure running the full Fabric benchmark per evaluation.

    The original mixed real/surrogate production path is kept by calling the
    optimizer with ``evaluator=None`` (its default), so real-mode behavior is
    unchanged.
    """
    if mode is None:
        mode = get_run_mode()
    if mode == "mock":
        return SyntheticBenchmark(low=np.array([1.0, 1.0]), high=np.array([20.0, 20.0]))

    def _real(params, rho=1.0):
        from copilotFabric.server.api import (get_config_parameters,
                                              get_mysql_connection, get_ssh_client)
        from model.aspsa.loss import evacuate_fabric_metric
        return evacuate_fabric_metric(get_ssh_client(), get_mysql_connection(),
                                      get_config_parameters(),
                                      np.asarray(params, dtype=float), "payload_function")

    return _real
