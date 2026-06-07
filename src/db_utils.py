import os
import pandas as pd
import logging
import psycopg2
from psycopg2.extensions import connection as Connection
from db_connection import create_connection
from log_info import setup_logging

setup_logging()


def clean_table_name(file_name: str) -> str:
    """
    Clean the file name to make it compatible as a SQL table name.

    Parameters:
    file_name (str): The original file name of the CSV file.

    Returns:
    str: The cleaned table name with lowercase characters and underscores instead of spaces or special characters.
    """
    return file_name.replace(".csv", "").replace("-", "_").replace(" ", "_").lower()


def create_tables_from_csv(
    connection: Connection, table_name: str, df: pd.DataFrame
) -> None:
    """
    Create a table in the PostgreSQL database based on the CSV file's structure.

    Parameters:
    connection (psycopg2.extensions.connection): The active database connection.
    table_name (str): The name of the table to be created.
    df (pandas.DataFrame): The dataframe containing the CSV data to infer column definitions.

    Returns:
    None
    """
    cursor = connection.cursor()
    column_definitions = generate_column_def(df)

    sql_create_table = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            id SERIAL PRIMARY KEY,
            {column_definitions}
        )
    """

    try:
        cursor.execute(sql_create_table)
        connection.commit()
        logging.info(f"Table {table_name} created.")
    except Exception as e:
        logging.exception(f"Error while creating {table_name} table: {e}")
    finally:
        cursor.close()


def generate_column_def(df: pd.DataFrame) -> str:
    """
    Generate SQL column definitions based on the DataFrame columns and data types.

    Parameters:
    df (pandas.DataFrame): The dataframe containing the CSV data.

    Returns:
    str: A string of SQL column definitions suitable for creating a table.
    """
    column_def = []

    for column in df.columns:
        if pd.api.types.is_integer_dtype(df[column]):
            column_type = "INT"
        elif pd.api.types.is_float_dtype(df[column]):
            column_type = "FLOAT"
        else:
            column_type = "VARCHAR"

        column_def.append(f"{column} {column_type}")

    unique_col = "Loan_ID"
    if unique_col in df.columns:
        column_def.append(f"UNIQUE ({unique_col})")

    return ", ".join(column_def)


def upload_data_from_csv(
    connection: Connection, table_name: str, df: pd.DataFrame
) -> None:
    """
    Upload data from the CSV file (as a DataFrame) to the PostgreSQL database.

    Parameters:
    connection (psycopg2.extensions.connection): The active database connection.
    table_name (str): The name of the table where the data will be inserted.
    df (pandas.DataFrame): The dataframe containing the CSV data to be uploaded.

    Returns:
    None
    """
    cursor = connection.cursor()

    columns = ", ".join(df.columns)
    values_placeholder = ", ".join(["%s"] * len(df.columns))
    insert_query = f"INSERT INTO {table_name} ({columns}) VALUES ({values_placeholder})"

    try:
        connection.autocommit = False

        for _, row in df.iterrows():
            try:
                cursor.execute(insert_query, tuple(row))
            except psycopg2.IntegrityError as e:
                logging.warning(f"Skipping row due to integrity error: {e}")
                connection.rollback()  # Rollback the current transaction
                continue
            except Exception as e:
                logging.error(f"Error inserting row into {table_name}: {e}")
                connection.rollback()  # Rollback the current transaction
                continue

        # Commit the transaction if all rows are processed
        connection.commit()
        logging.info(f"Data uploaded to {table_name} successfully.")

    except Exception as e:
        # Rollback the transaction in case of a general error
        connection.rollback()
        logging.error(f"Error uploading data to {table_name}: {e}")

    finally:
        cursor.close()
        connection.autocommit = True  # Restore default autocommit mode


def process_csv_file(data_dir: str) -> None:
    """
    Process all CSV files in a given directory, create tables, and upload data to the PostgreSQL database.

    Parameters:
    data_dir (str): The directory where the CSV files are located.

    Returns:
    None
    """
    if not os.path.exists(data_dir) or not os.listdir(data_dir):
        logging.info(f"No CSV files found in directory: {data_dir}")
        print(f"No CSV files found in directory: {data_dir}")
        return

    connection = create_connection()
    if not connection:
        logging.info("Failed to connect to the database.")
        print("Failed to connect to the database.")
        return

    for file_name in os.listdir(data_dir):
        if file_name.endswith(".csv"):
            table_name = clean_table_name(file_name)
            file_path = os.path.join(data_dir, file_name)
            df = pd.read_csv(file_path)

            create_tables_from_csv(connection, table_name, df)
            upload_data_from_csv(connection, table_name, df)

    connection.close()
