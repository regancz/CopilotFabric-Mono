import os
import shutil
import time
from typing import Optional, Protocol, Sequence

import joblib
import pandas as pd
import torch
from minio.commonconfig import SnowballObject
from sklearn.ensemble import AdaBoostRegressor
from sklearn.metrics import make_scorer, mean_absolute_error
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from torch import optim, nn
from xgboost import XGBRegressor

from model.prediction.mutil_layer_prediction_model import RegressionModel
from copilotFabric.server.api import get_engine
from copilotFabric.server.config import load_config
from copilotFabric.server.service import get_logger, get_minio_client, get_model_config


def _models_dir():
    return load_config().get("Models", {}).get("Dir", "./models")


class ModelStorage(Protocol):
    """Upload a trained model artifact to persistent storage."""

    def upload(self, local_path: str, object_name: str) -> None: ...


class MinioStorage:
    """ModelStorage backed by MinIO (the production upload path)."""

    def __init__(self, client, bucket: str = "copilotfabric"):
        self._client = client
        self._bucket = bucket

    def upload(self, local_path: str, object_name: str) -> None:
        self._client.upload_snowball_objects(
            self._bucket,
            [SnowballObject(object_name, filename=local_path)],
        )


class LocalStorage:
    """ModelStorage writing to a local directory (tests, offline runs)."""

    def __init__(self, root: str):
        self._root = root

    def upload(self, local_path: str, object_name: str) -> None:
        dest = os.path.join(self._root, object_name.lstrip("/"))
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(local_path, dest)


def bpnn_predict_model(df: Optional[pd.DataFrame] = None,
                       storage: Optional[ModelStorage] = None,
                       models_dir: Optional[str] = None,
                       epochs: Optional[int] = None) -> dict:
    """Train BPNN models per payload/target and upload them.

    Returns {payload:target: mae-style final loss}. Missing arguments fall
    back to the production defaults (SQL source, MinIO, Models.Dir, 101 epochs).
    """
    if df is None:
        df = pd.read_sql(get_model_config()['prediction']['bpnn']['table'], con=get_engine())
    if storage is None:
        storage = MinioStorage(get_minio_client())
    if models_dir is None:
        models_dir = _models_dir()
    max_epochs = 101 if epochs is None else epochs
    results = {}
    for payload_method in ['create', 'modify', 'open', 'query', 'transfer']:
        for target_col in ['throughput', 'avg_latency', 'disc_write']:
            df_curr = df[df['bench_config'].isin([payload_method])]
            peer_config = df_curr[
                ['peer_gossip_dialTimeout',
                 'peer_gossip_aliveTimeInterval',
                 'peer_deliveryclient_reConnectBackoffThreshold',
                 'peer_gossip_publishCertPeriod',
                 'peer_gossip_election_leaderElectionDuration',
                 'peer_keepalive_minInterval',
                 'peer_gossip_maxBlockCountToStore',
                 'peer_deliveryclient_connTimeout',
                 'peer_gossip_requestStateInfoInterval',
                 'peer_keepalive_client_timeout',
                 'peer_discovery_authCacheMaxSize',
                 'peer_discovery_authCachePurgeRetentionRatio']]
            orderer_config = df_curr[
                ['Orderer_BatchSize_PreferredMaxBytes',
                 'Orderer_BatchSize_MaxMessageCount',
                 'Orderer_General_Authentication_TimeWindow',
                 'Orderer_General_Keepalive_ServerInterval',
                 'Orderer_BatchSize_AbsoluteMaxBytes']]
            metric = df_curr[['throughput', 'avg_latency', 'error_rate', 'disc_write', 'gossip_state_commit_duration',
                              'broadcast_validate_duration',
                              'blockcutter_block_fill_duration', 'broadcast_enqueue_duration']]
            save_path = os.path.join(models_dir, "model_dict", "bpnn",
                                     f"bpnn_{payload_method}_{target_col}.pth")
            object_name = f"/model_dict/bpnn/bpnn_{payload_method}_{target_col}"
            model = RegressionModel()
            # model = SLRegressionModel()
            optimizer = optim.Adam(model.parameters(), lr=0.01)
            target_df_prev = metric[[target_col]]
            target_tensor = torch.tensor(target_df_prev.values).float()
            start_time = time.time()
            repeat_times = 0
            last_loss = 0
            for epoch in range(max_epochs):
                optimizer.zero_grad()
                model.eval()
                output = model(peer_config, orderer_config, metric)
                criterion = nn.L1Loss()
                # mse_loss = criterion(torch.expm1(output), torch.expm1(target_tensor))
                loss = criterion(output, target_tensor)
                # loss = torch.sqrt(loss)
                loss.backward()
                optimizer.step()
                if (epoch + 1) % 100 == 0:
                    print(
                        f"Epoch {epoch + 1}: Loss: {loss.item()}")
                if last_loss == loss.item():
                    repeat_times += 1
                last_loss = loss.item()
                if repeat_times == 5:
                    os.makedirs(os.path.dirname(save_path), exist_ok=True)
                    torch.save(model.state_dict(), save_path)
                    storage.upload(save_path, object_name)
                    break
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            torch.save(model.state_dict(), save_path)
            storage.upload(save_path, object_name)
            end_time = time.time()
            elapsed_time = end_time - start_time
            get_logger().info(f"bpnn Model Train Time: {elapsed_time} Loss: {last_loss}")
            results[f"{payload_method}:{target_col}"] = float(last_loss)
    return results


def baseline_predict_model(df: Optional[pd.DataFrame] = None,
                           storage: Optional[ModelStorage] = None,
                           models_dir: Optional[str] = None,
                           model_names: Optional[Sequence[str]] = None) -> dict:
    """Train baseline regressors per payload/model/target and upload them.

    Returns {payload:model:target: mae}. Missing arguments fall back to the
    production defaults (SQL source, MinIO, Models.Dir, all four models).
    """
    if storage is None:
        storage = MinioStorage(get_minio_client())
    if models_dir is None:
        models_dir = _models_dir()
    if model_names is None:
        model_names = ('xgboost', 'svr', 'adaboost', 'kneighbors')
    results = {}
    for payload_function in ['create', 'modify', 'query', 'open', 'query', 'transfer']:
        if df is None:
            df_payload = pd.read_sql(get_model_config()['prediction']['bpnn']['table'], con=get_engine())
        else:
            df_payload = df
        df_payload = df_payload.head(100)
        df_payload = df_payload[df_payload['bench_config'].isin([payload_function])]
        peer_config = df_payload[
            ['peer_gossip_dialTimeout',
             'peer_gossip_aliveTimeInterval',
             'peer_deliveryclient_reConnectBackoffThreshold',
             'peer_gossip_publishCertPeriod',
             'peer_gossip_election_leaderElectionDuration',
             'peer_keepalive_minInterval',
             'peer_gossip_maxBlockCountToStore',
             'peer_deliveryclient_connTimeout',
             'peer_gossip_requestStateInfoInterval',
             'peer_keepalive_client_timeout',
             'peer_discovery_authCacheMaxSize',
             'peer_discovery_authCachePurgeRetentionRatio']]
        orderer_config = df_payload[
            ['Orderer_BatchSize_PreferredMaxBytes',
             'Orderer_BatchSize_MaxMessageCount',
             'Orderer_General_Authentication_TimeWindow',
             'Orderer_General_Keepalive_ServerInterval',
             'Orderer_BatchSize_AbsoluteMaxBytes']]
        metric = df_payload[['throughput', 'avg_latency', 'error_rate', 'disc_write', 'gossip_state_commit_duration',
                     'broadcast_validate_duration',
                     'blockcutter_block_fill_duration', 'broadcast_enqueue_duration']]
        features = pd.concat([peer_config, orderer_config], axis=1)
        for name in model_names:
            for target_col in ['throughput', 'avg_latency', 'disc_write']:
                target = metric[target_col]
                X_train, X_test, y_train, y_test = train_test_split(features, target, test_size=0.2, random_state=42)
                scaler = StandardScaler()
                X_train_scaled = scaler.fit_transform(X_train)
                X_test_scaled = scaler.transform(X_test)
                scoring = {'Error': make_scorer(mean_absolute_error)}
                model = None
                param_grid = {}
                if name == 'xgboost':
                    model = XGBRegressor()
                    param_grid = {
                        # 'learning_rate': [0.1, 0.5, 0.8, 1.2, 2],
                        'max_depth': [3, 4, 5, 9],
                        'n_estimators': [150, 200],
                        'subsample': [0.3, 0.6, 0.8, 0.9, 1.0],
                        'colsample_bytree': [0.3, 0.5, 0.8],
                    }
                elif name == 'svr':
                    model = SVR()
                    param_grid = {
                        'kernel': ['linear', 'rbf', 'poly'],
                        # 'gamma': [0.1, 0.2, 0.3],
                        # 'C': [0.1, 1, 10],
                    }
                elif name == 'adaboost':
                    model = AdaBoostRegressor()
                    param_grid = {
                        'n_estimators': [50, 100, 150, 200],
                        # 'learning_rate': [0.1, 0.5, 0.8, 1.2, 2],
                    }
                elif name == 'kneighbors':
                    model = KNeighborsRegressor()
                    param_grid = {
                        'n_neighbors': [3, 5, 7, 9],
                        # 'weights': ['uniform', 'distance'],
                        # 'algorithm': ['auto', 'ball_tree', 'kd_tree', 'brute'],
                        # 'leaf_size': [20, 40, 50],
                    }
                grid = GridSearchCV(model, param_grid, scoring=scoring, refit='Error', cv=5)
                grid.fit(X_train_scaled, y_train.values)
                best_params = grid.best_params_
                best_model = grid.best_estimator_
                predictions = best_model.predict(X_test_scaled)
                save_path = os.path.join(models_dir, "model_dict", name,
                                         f"{name}_{payload_function}_{target_col}.pkl")
                os.makedirs(os.path.dirname(save_path), exist_ok=True)
                joblib.dump(best_model, save_path)
                mae = mean_absolute_error(y_test, predictions)
                get_logger().info(f"Model: {name} Metric: {target_col} Best parameters: {best_params} MAE: {mae}")
                print(f"Model: {name} Metric: {target_col} Best parameters: {best_params} MAE: {mae}")
                storage.upload(save_path, f"/model_dict/{name}/{name}_{payload_function}_{target_col}")
                results[f"{payload_function}:{name}:{target_col}"] = float(mae)
    return results
