""" Python file for loading JSON master data into the Postgres database. """
# pylint: disable=W0621 # Disable variable name warning
import logging  # For tracking what the script is doing
import os  # For file/directory operations
import json  # For parsing JSON files
from datetime import datetime  # For handling date and time
from dotenv import dotenv_values  # Loads environment variables from .env file
from psycopg2 import connect, sql  # PostgreSQL database adapter
from psycopg2.extensions import connection

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def get_db_connection(config: dict) -> connection:
    """Returns a live connection to local computer first"""
    return connect(dbname=config["DATABASE_NAME"],
                   user=config["DATABASE_USERNAME"],
                   password=config["DATABASE_PASSWORD"],
                   host=config["DATABASE_IP"],
                   port=config["DATABASE_PORT"])

# Insert the Master (Static) Data into the database first


def load_json_files(data_dir: str) -> list[dict]:
    """Return a list of exhibition JSON file paths."""
    return [
        os.path.join(data_dir, f)
        for f in os.listdir(data_dir)
        if f.startswith('lmnh_') and f.endswith('.json')
    ]


def load_exhibition_data(filepath: str) -> dict:
    """Load and return exhibition data from a JSON file."""
    with open(filepath, 'r', encoding='utf-8') as file:
        data = json.load(file)
    return data


def insert_exhibition(cursor, exhibition_data: dict):
    """Insert a single exhibition into the database."""
    # Hint: You need to map JSON keys to database columns
    # EXHIBITION_NAME -> exhibition_name, etc.

    # Parse the date from DD/MM/YY to a proper date object
    date_str = exhibition_data.get('START_DATE')
    start_date = datetime.strptime(date_str, '%d/%m/%y').date()

    insert_query = sql.SQL("""
        INSERT INTO exhibitions (exhibition_id, exhibition_name, floor, department, start_date, description)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (exhibition_id) DO NOTHING;
    """)
    cursor.execute(insert_query, (
        int(exhibition_data.get('EXHIBITION_ID').split('_')[1]),
        exhibition_data.get('EXHIBITION_NAME'),
        exhibition_data.get('FLOOR'),
        exhibition_data.get('DEPARTMENT'),
        start_date,
        exhibition_data.get('DESCRIPTION')
    ))


def main_insert_master_data(config: dict):
    """Main function to insert master data into the database."""
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    json_files = load_json_files(data_dir)

    conn = get_db_connection(config)
    cursor = conn.cursor()

    for filepath in json_files:
        exhibition_data = load_exhibition_data(filepath)
        insert_exhibition(cursor, exhibition_data)

    conn.commit()
    cursor.close()
    conn.close()


if __name__ == "__main__":
    # Extract master data
    config = dotenv_values()
    main_insert_master_data(config)
