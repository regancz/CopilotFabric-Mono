import numpy as np
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM
from pymoo.operators.sampling.rnd import FloatRandomSampling
from pymoo.optimize import minimize
from pymoo.termination import get_termination

from copilotFabric.server.service.benchmark import SyntheticBenchmark
from model.aspsa.optimizer import spsa_maximize_optimize
from model.moo.test_ngsa2_2target import FabricProblem
from model.mopso import p_objective
from model.mopso.Mopso import Mopso


class StubModel:
    """Minimal regressor stand-in: .predict(X) -> constant per row."""

    def __init__(self, value):
        self.value = value

    def predict(self, X):
        X = np.asarray(X)
        n = X.shape[0] if X.ndim > 1 else 1
        return np.full(n, self.value)


def test_synthetic_evaluator_deterministic():
    a = SyntheticBenchmark(seed=42, noise=0.5, low=np.zeros(2), high=np.ones(2))
    b = SyntheticBenchmark(seed=42, noise=0.5, low=np.zeros(2), high=np.ones(2))
    x = np.array([0.3, 0.7])
    assert a(x, 1.0) == b(x, 1.0)


def test_spsa_moves_toward_optimum_on_synthetic_surface():
    # normalized search space of spsa_maximize_optimize is [1,20]^2 and it starts
    # at [10,10]; placing the synthetic optimum at [12.5,12.5] puts it within one
    # perturbation step so improvement is deterministic for any perturbation draw.
    surface = SyntheticBenchmark(seed=7, noise=0.0,
                                 low=np.array([10.0, 10.0]), high=np.array([15.0, 15.0]))
    start_score = surface(np.array([10.0, 10.0]), 1.0)
    best_params, objective_values, best_objective, *_ = spsa_maximize_optimize(
        np.array([10.0, 10.0]), rho=1, num_iterations=20, a=1, c=2, A=1,
        alpha=0.602, gamma=0.101, low=np.array([1.0, 1.0]), high=np.array([20.0, 20.0]),
        evaluator=surface)
    assert best_objective > start_score


def test_nsga2_problem_evaluates_with_injected_models():
    def provider(name):
        return StubModel({"throughput": 5.0, "avg_latency": 2.0}[name])

    problem = FabricProblem(model_provider=provider)
    out = {}
    problem._evaluate(np.full((6, 2), 10.0), out)
    assert out["F"].shape == (6, 2)

    algorithm = NSGA2(pop_size=6, n_offsprings=6, sampling=FloatRandomSampling(),
                      crossover=SBX(prob=0.9, eta=15), mutation=PM(eta=20),
                      eliminate_duplicates=True)
    res = minimize(problem, algorithm, get_termination("n_gen", 1), seed=1, verbose=False)
    assert res.F.ndim == 2 and res.F.shape[1] == 2


def test_mopso_runs_with_injected_models():
    p_objective.set_model_provider(lambda name: StubModel(5.0))
    mopso_ = Mopso(10, np.array([20.0, 20.0]), np.array([1.0, 1.0]), 300, 10)
    pareto_in, pareto_fitness = mopso_.done(2)
    assert len(pareto_in) > 0
    p_objective.set_model_provider(None)  # restore joblib default


def test_default_evaluator_still_uses_real_path(monkeypatch):
    import model.aspsa.optimizer as opt

    calls = {"real": 0, "surrogate": 0}

    def fake_real(*args, **kwargs):
        calls["real"] += 1
        return 1.0

    def fake_surrogate(*args, **kwargs):
        calls["surrogate"] += 1
        return 1.0

    monkeypatch.setattr(opt, "get_ssh_client", lambda: object())
    monkeypatch.setattr(opt, "get_mysql_connection", lambda: object())
    monkeypatch.setattr(opt, "get_config_parameters", lambda: {})
    monkeypatch.setattr(opt, "evacuate_fabric_metric", fake_real)
    monkeypatch.setattr(opt, "evacuate_fabric_metric_prediction_model", fake_surrogate)

    # call through the patched module object: test_import_side_effects may have
    # re-imported model.aspsa.optimizer, so top-level imports can be stale.
    opt.spsa_maximize_optimize(np.array([10.0, 10.0]), rho=1, num_iterations=1, a=1, c=2,
                               A=1, alpha=0.602, gamma=0.101, low=np.array([1.0, 1.0]),
                               high=np.array([20.0, 20.0]), evaluator=None)
    assert calls["real"] >= 1
    assert calls["surrogate"] >= 2


def test_mopso_mock_mode_does_not_leak_model_provider(monkeypatch, tmp_path):
    import numpy as np

    import copilotFabric.server.service.optimize as service_optimize
    import model.mopso.p_objective as p_objective_mod

    class FakeMopso:
        def __init__(self, *args, **kwargs):
            pass

        def done(self, cycle_):
            return np.zeros((1, 2)), np.zeros((1, 2))

    monkeypatch.setattr(service_optimize, "Mopso", FakeMopso)
    monkeypatch.setattr(service_optimize, "get_run_mode", lambda: "mock")
    monkeypatch.setattr(p_objective_mod, "get_hlf_boundary",
                        lambda: p_objective_mod.pd.DataFrame(
                            {"Name": ["a", "b"], "Lower": [1.0, 1.0], "Upper": [2.0, 2.0]}))
    monkeypatch.setenv("COPILOTFABRIC_LOGGING__DIR", str(tmp_path))

    service_optimize.mopso_maximize()

    assert p_objective_mod._model_provider is None, "mock provider must not leak past the call"


def test_param_range_loading_is_cwd_independent(monkeypatch, tmp_path):
    from model.aspsa.optimizer import get_hlf_boundary_2metirc
    from model.mopso import p_objective

    monkeypatch.chdir(tmp_path)  # any CWD must work, not just model/mopso
    assert len(p_objective.get_hlf_boundary()) == 17
    assert len(get_hlf_boundary_2metirc()) == 2
