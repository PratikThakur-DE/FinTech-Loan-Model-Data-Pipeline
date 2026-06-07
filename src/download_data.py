import os
import subprocess
import logging
from dotenv import load_dotenv
from log_info import setup_logging

load_dotenv()
setup_logging()


def check_kaggle_credentials():
    """Check if Kaggle credentials are set."""
    kaggle_username = os.getenv("KAGGLE_USERNAME")
    kaggle_key = os.getenv("KAGGLE_KEY")

    if not kaggle_username or not kaggle_key:
        logging.info(
            "Kaggle credentials are not set. Please set KAGGLE_USERNAME and KAGGLE_KEY in the .env file."
        )
        return False
    return True


def download_dataset():
    """Download dataset using Kaggle CLI."""
    try:
        result = subprocess.run(
            [
                "kaggle",
                "datasets",
                "download",
                "-d",
                "vikasukani/loan-eligible-dataset",
                "-p",
                "./data",
                "--unzip",
            ],
            check=True,
            text=True,
            capture_output=True,
        )
        logging.info(f"Dataset downloaded and unzipped successfully.{result.stdout}")

    except subprocess.CalledProcessError as e:
        print(
            "Failed to download the dataset. Please check your credentials and network connection."
        )
        logging.exception(f"Failed to download the dataset. {e.stderr}")
