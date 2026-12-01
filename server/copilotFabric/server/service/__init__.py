import logging

from minio import Minio

from Model.initialize import read_yaml_config

logger = logging.getLogger("model_service")
file_handler = logging.FileHandler('./logs/CopilotFabric.log')
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

minio_client = Minio(
    "<lab-host-a>:9000",
    access_key="<minio-access-key>",
    secret_key="<minio-secret-key>",
    secure=False
)

model_config = read_yaml_config('copilotFabric/server/model_config.yaml')


