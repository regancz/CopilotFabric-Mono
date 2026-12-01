from pathlib import Path

import pandas as pd

from copilotFabric.server.service.prediction_model import (LocalStorage,
                                                           baseline_predict_model,
                                                           bpnn_predict_model)

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "prediction_dataset.csv"


def test_bpnn_predict_model_trains_on_fixture_and_uploads_local(tmp_path):
    df = pd.read_csv(FIXTURE)
    storage = LocalStorage(str(tmp_path))
    result = bpnn_predict_model(df=df, storage=storage,
                                models_dir=str(tmp_path / "models"), epochs=2)
    assert result, "training summary must not be empty"
    # upload object names mirror the MinIO keys and carry no file extension
    assert list((tmp_path / "model_dict" / "bpnn").iterdir()), "uploaded model artifacts expected"


def test_baseline_predict_model_trains_on_fixture(tmp_path):
    df = pd.read_csv(FIXTURE)
    storage = LocalStorage(str(tmp_path))
    result = baseline_predict_model(df=df, storage=storage,
                                    models_dir=str(tmp_path / "models"),
                                    model_names=("kneighbors",))
    assert result, "training summary must not be empty"
    assert list((tmp_path / "models").rglob("*.pkl")), "model files expected under models_dir"
