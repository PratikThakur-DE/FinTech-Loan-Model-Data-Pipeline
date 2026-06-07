import os
import psycopg2
import logging
from psycopg2 import OperationalError
from dotenv import load_dotenv
from log_info import setup_logging

setup_logging()
load_dotenv()

# Load DB credentials from environment variables
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME")


def connect_to_postgres(db: str = "postgres"):
    """
    Connect to a PostgreSQL database (default is 'postgres').

    Args:
        db (str): The name of the database to connect to. Defaults to 'postgres'.

    Returns:
        connection: A psycopg2 connection object or None if connection fails.
    """
    try:
        connection = psycopg2.connect(
            user=db_user, password=db_password, host=db_host, port=db_port, database=db
        )
        logging.info(f"Connected to the '{db}' database.")
        return connection
    except OperationalError as e:
        logging.error(f"Error connecting to the '{db}' database: {e}")
        return None


def create_database():
    """
    Create the target database if it doesn't exist.
    """
    # Connect to the default 'postgres' database
    connection = connect_to_postgres("postgres")
    if not connection:
        return

    connection.autocommit = True
    cursor = connection.cursor()

    try:
        # Check if the target database exists
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
        exists = cursor.fetchone()

        if not exists:
            cursor.execute(f"CREATE DATABASE {db_name};")
            logging.info(f"Database '{db_name}' created successfully.")
        else:
            logging.info(f"Database '{db_name}' already exists.")
    except Exception as e:
        logging.error(f"Error creating the database: {e}")
    finally:
        cursor.close()
        connection.close()


def create_connection():
    """
    Ensure the target database exists and then connect to it.

    Returns:
        connection: A psycopg2 connection object or None if connection fails.
    """
    create_database()
    return connect_to_postgres(db_name)
