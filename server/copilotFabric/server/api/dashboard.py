from flask import Blueprint, jsonify

from Benchmark_Deploy_Tool.deploy_fabric import ssh_run_command
from copilotFabric.server.api import get_ssh_client
from copilotFabric.server.config import get_run_mode

# canned sample counts for Run.Mode=mock (no infrastructure)
data = {
    'peer_nodes_count': 4,
    'organizations': 2,
    'orderer_nodes_count': 3,
    'ca_count': 2,
    'channel': 1,
    'block_height': 155,
    'transaction_count': 302,
    'chaincode_count': 2
}

dashboard_api = Blueprint('dashboard_api', __name__)


def _count_over_ssh(command, sample_key):
    if get_run_mode() == "mock":
        return jsonify({'data': {'count': data[sample_key]}, 'code': 20000})
    outputs = ssh_run_command(get_ssh_client(), [command])
    return jsonify({'data': {'count': outputs}, 'code': 20000})


@dashboard_api.route('/count/peer', methods=['GET'])
def get_peer_nodes_count():
    return _count_over_ssh(
        "docker ps -a --filter 'name=^peer' --format '{{.Names}}' | wc -l",
        'peer_nodes_count')


@dashboard_api.route('/count/organization', methods=['GET'])
def get_organizations():
    return _count_over_ssh(
        "docker ps --format '{{.Names}}' | grep '^peer' | grep -o 'org[0-9]*' | sort -u | wc -l",
        'organizations')


@dashboard_api.route('/count/orderer', methods=['GET'])
def get_orderer_nodes_count():
    return _count_over_ssh(
        "docker ps -a --filter 'name=^orderer' --format '{{.Names}}' | wc -l",
        'orderer_nodes_count')


@dashboard_api.route('/count/ca', methods=['GET'])
def get_ca_count():
    return _count_over_ssh(
        "docker ps -a --filter 'name=^ca' --format '{{.Names}}' | wc -l",
        'ca_count')


@dashboard_api.route('/count/chaincode', methods=['GET'])
def get_chaincode_count():
    return _count_over_ssh(
        "docker ps --format '{{.Names}}' | grep '^dev-peer' | awk -F- '{print $3}' | sort -u | wc -l",
        'chaincode_count')


# channel / block height / transaction counts come from the monitoring stack
# (Prometheus/Grafana); there is no SSH command path for them.
@dashboard_api.route('/count/channel', methods=['GET'])
def get_channel():
    return jsonify({'data': {'count': data['channel']}, 'code': 20000})


@dashboard_api.route('/count/blockHeight', methods=['GET'])
def get_block_height():
    return jsonify({'data': {'count': data['block_height']}, 'code': 20000})


@dashboard_api.route('/count/transaction', methods=['GET'])
def get_transaction_count():
    return jsonify({'data': {'count': data['transaction_count']}, 'code': 20000})
