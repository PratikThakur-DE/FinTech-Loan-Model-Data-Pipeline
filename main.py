import os
import logging
import sys
from src.download_data import download_dataset
from src.db_utils import process_csv_file
from src.log_info import setup_logging


def run_application():
    """
    Main function to run the data pipeline application.

    This function performs the following tasks:
    1. Sets up logging for the application.
    2. Checks if the dataset directory exists and contains data.
        - If not, it downloads the dataset from Kaggle.
        - If it already exists, it skips the download.
    3. Processes the CSV files in the specified directory.
        - If CSV files are present, it processes them.
        - If not, it logs an error indicating that no CSV files were found.

    Exceptions during the downloading and processing steps are caught and logged.
    """
    setup_logging()

    data_dir = "./data"

    # Download dataset
    logging.info("Starting dataset download")
    try:
        if not os.path.exists(data_dir) or not os.listdir(data_dir):
            download_dataset()
            logging.info("Dataset downloaded successfully.")
        else:
            logging.info("Dataset already exists. Skipping download.")
    except Exception as e:
        logging.exception(f"An error occurred while downloading the dataset: {e}")

    sys.exit()
    
    # Process CSV files
    logging.info(f"Processing CSV files in directory: {data_dir}...")
    try:
        if os.path.exists(data_dir) and os.listdir(data_dir):
            process_csv_file(data_dir)
            logging.info(f"Successfully processed CSV files in {data_dir}")
        else:
            logging.error(f"No CSV files found in directory: {data_dir}")
    except Exception as e:
        logging.exception(f"An error occurred while processing CSV files: {e}")


if __name__ == "__main__":
    run_application()
