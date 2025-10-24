"""Script to extract files from an S3 bucket and save them locally."""
# pylint: disable=W0621 # Disable variable name warning
import logging  # For tracking what the script is doing
import os  # For file/directory operations
from dotenv import dotenv_values  # Loads environment variables from .env file
from boto3 import client  # AWS SDK for Python


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_s3_client(config: dict) -> client:
    """Create and return an S3 client using credentials from config."""
    return client(
        "s3",
        aws_access_key_id=config["ACCESS_KEY_ID"],
        aws_secret_access_key=config["SECRET_ACCESS_KEY"],
    )


if __name__ == "__main__":
    config = dotenv_values()
    s3_client = get_s3_client(config)

    # Ensure data directory exists
    os.makedirs("./data", exist_ok=True)

    bucket = s3_client.list_objects_v2(Bucket="sigma-resources-museum")

    for f in bucket["Contents"]:
        s3_client.download_file(
            "sigma-resources-museum", f["Key"], f"./data/{f['Key']}"
        )
