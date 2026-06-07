import os
import pandas as pd
import pytest
from unittest.mock import patch, MagicMock
from src.db_utils import (
    clean_table_name,
    create_tables_from_csv,
    upload_data_from_csv,
    process_csv_file,
)


def test_clean_table_name():
    """
    Test that clean_table_name correctly cleans the table name.
    """
    assert clean_table_name("Loan Eligible.csv") == "loan_eligible"
    assert clean_table_name("Loan-Data.csv") == "loan_data"


@pytest.fixture
def mock_create_connection():
    with patch("src.db_utils.create_connection") as mock_create_conn:
        mock_conn = MagicMock()
        mock_create_conn.return_value = mock_conn
        yield mock_conn


@pytest.fixture
def mock_read_csv():
    with patch("pandas.read_csv") as mock_read_csv:
        yield mock_read_csv


@pytest.fixture
def mock_listdir():
    with patch("os.listdir") as mock_listdir:
        yield mock_listdir


def test_process_csv_file(mock_listdir, mock_read_csv, mock_create_connection):
    """    
    Test the process_csv_file function to ensure it correctly processes a CSV file.
    """
    mock_listdir.return_value = ["test_file.csv"]
    mock_df = pd.DataFrame({"col1": [1, 2], "col2": [3.1, 4.2]})
    mock_read_csv.return_value = mock_df

    mock_conn = mock_create_connection
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor

    process_csv_file("./data")

    # Check that table creation and data insertion were called
    assert mock_cursor.execute.called
    assert mock_conn.commit.called


def test_create_tables_from_csv(mock_create_connection):
    """
    Test that table creation SQL is generated and executed correctly.
    """
    mock_conn = mock_create_connection
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor

    # Create a mock DataFrame
    mock_df = pd.DataFrame({"col1": [1, 2], "col2": [3.1, 4.2]})

    create_tables_from_csv(mock_conn, "test_table", mock_df)

    # Check that SQL CREATE TABLE was executed
    assert mock_cursor.execute.called
    assert mock_conn.commit.called


def test_upload_data_from_csv(mock_create_connection):
    """
    Test that data upload SQL is generated and executed correctly.
    """
    mock_conn = mock_create_connection
    mock_cursor = MagicMock()
    mock_conn.cursor.return_value = mock_cursor

    # Create a mock DataFrame
    mock_df = pd.DataFrame({"col1": [1, 2], "col2": [3.1, 4.2]})

    upload_data_from_csv(mock_conn, "test_table", mock_df)

    # Check that INSERT INTO SQL was executed
    assert mock_cursor.execute.called
    assert mock_conn.commit.called
