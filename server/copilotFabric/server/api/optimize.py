from flask import Blueprint, jsonify

from Benchmark_Deploy_Tool.deploy_fabric import run_fabric
from copilotFabric.server.api import (get_config_parameters, get_mysql_connection,
                                     get_ssh_client)
from copilotFabric.server.config import get_run_mode
from copilotFabric.server.service.optimize import (aspsa_maximize, moaspsa_minimize,
                                                   mopso_maximize)
from copilotFabric.server.service.prediction_model import (baseline_predict_model,
                                                           bpnn_predict_model)

# canned sample payload for Run.Mode=mock (no infrastructure)
data = {
    'peer_nodes_count': 2,
    'organizations': 1,
    'orderer_nodes_count': 3,
    'ca_count': 2,
    'channel': 1,
    'block_height': 7312,
    'transaction_count': 5680,
    'chaincode_count': 3
}

optimize_api = Blueprint('optimize_api', __name__)

_SUCCESS = {'data': {'status': 'success'}, 'code': 20000}


@optimize_api.route('/model/fabricBenchmark', methods=['POST'])
def fabric_benchmark():
    if get_run_mode() != "mock":
        run_fabric(get_ssh_client(), get_mysql_connection(), get_config_parameters(), 'default', '')
    return jsonify(_SUCCESS)


@optimize_api.route('/model/bpnnPrediction', methods=['POST'])
def bpnn_prediction():
    if get_run_mode() != "mock":
        bpnn_predict_model()
    return jsonify(_SUCCESS)


@optimize_api.route('/model/baselinePrediction', methods=['POST'])
def baseline_prediction():
    if get_run_mode() != "mock":
        baseline_predict_model()
    return jsonify(_SUCCESS)


@optimize_api.route('/model/aspsaOptimize', methods=['POST'])
def aspsa_optimize():
    if get_run_mode() != "mock":
        aspsa_maximize()
    return jsonify(_SUCCESS)


@optimize_api.route('/model/moaspsaOptimize', methods=['POST'])
def moaspsa_optimize():
    if get_run_mode() != "mock":
        moaspsa_minimize()
    return jsonify(_SUCCESS)


@optimize_api.route('/model/mopsoOptimize', methods=['POST'])
def mopso_optimize():
    if get_run_mode() == "mock":
        return jsonify(_SUCCESS)
    mopso_output = mopso_maximize()
    return jsonify({'data': mopso_output, 'code': 20000})
