from minio.commonconfig import SnowballObject

from copilotFabric.server.service import get_minio_client


def upload_model():
    get_minio_client().upload_snowball_objects(
        "copilotfabric",
        [
            SnowballObject(f"test_bpnn_avg_latency",
                           filename='models/model_dict/bpnn/bpnn_avg_latency.pth'),
        ],
    )


if __name__ == '__main__':
    upload_model()
