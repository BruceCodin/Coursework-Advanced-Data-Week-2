""" Main Python file for pipeline ETL process. """
# pylint: disable=W0621,W1203,R0911 # Disable variable name, f string warning
import logging  # For tracking what the script is doing
from datetime import datetime  # For handling date and time
import json  # For parsing JSON messages
import re  # For regular expression operations
from dotenv import dotenv_values  # Loads environment variables from .env file
from psycopg2 import connect, sql  # PostgreSQL database adapter
from psycopg2.extensions import connection
from confluent_kafka import Consumer  # Kafka consumer library


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

TOPIC = 'lmnh'


def get_db_connection(config: dict) -> connection:
    """Returns a live connection to local PostgreSQL database."""
    return connect(dbname=config["DATABASE_NAME"],
                   user=config["DATABASE_USERNAME"],
                   password=config["DATABASE_PASSWORD"],
                   host=config["DATABASE_IP"],
                   port=config["DATABASE_PORT"])


def is_valid_time(timestamp: str) -> bool:
    """ Checks if the timestamp is within operating hours (8:45am - 6:15pm). """
    match = re.search(r'T(\d{2}):(\d{2}):', timestamp)

    if not match:
        logging.warning(f"Could not parse timestamp: {timestamp}")
        return False

    hour, minute = int(match.group(1)), int(match.group(2))
    if (hour, minute) < (8, 45) or (hour, minute) > (18, 15):
        return False

    return True


def validate_message(data: dict) -> bool:
    """ Validates the message from the lmnh kafka topic. """
    # 1. Check required keys exist
    required_keys = ['at', 'site', 'val']
    if not all(key in data for key in required_keys):
        logging.warning(f"Missing required keys: {data}")
        return False
    # 2. Validate time (8:45am - 6:15pm)
    if not is_valid_time(data['at']):
        logging.warning(f"Outside operating hours: {data['at']}")
        return False

    # 3. Validate val is not None
    if data['val'] is None:
        logging.warning(f"Null value detected: {data}")
        return False

    # 4. Validate rating range - Sometimes we get an literal string in the val field
    try:
        if int(data['val']) < -1 or int(data['val']) > 4:
            logging.warning(f"Invalid rating {data['val']}: {data}")
            return False
    except (ValueError, TypeError):
        logging.warning(f"Invalid rating type {data['val']}: {data}")
        return False

    # 5. If assistance request, validate type exists and is valid
    if str(data['val']) == '-1':
        if 'type' not in data:
            logging.warning(f"Assistance request missing type: {data}")
            return False
        if str(data['type']) not in ['0', '1']:
            logging.warning(f"Invalid assistance type {data['type']}: {data}")
            return False

    # 6. Site validation - Ensure sites are between 0 and 5
    if str(data['site']) not in ['0', '1', '2', '3', '4', '5']:
        logging.warning(f"Invalid site {data['site']}: {data}")
        return False

    return True


def insert_kiosk_interaction(cursor, data: dict):
    """Insert a validated kiosk interaction into the database."""
    # Parse timestamp
    timestamp = datetime.fromisoformat(data['at'].replace('+01:00', ''))
    exhibition_id = int(data['site'])

    # Determine if it's a rating or assistance
    if int(data['val']) == -1:
        # Assistance request
        rating_value = None
        button_type_id = int(data['type'])
    else:
        # Regular rating
        rating_value = int(data['val'])
        button_type_id = None

    insert_query = sql.SQL("""
        INSERT INTO kiosk_interactions 
        (interaction_at, exhibition_id, rating_value, button_type_id)
        VALUES (%s, %s, %s, %s);
    """)

    cursor.execute(insert_query, (
        timestamp,
        exhibition_id,
        rating_value,
        button_type_id
    ))


if __name__ == "__main__":
    config_vals = dotenv_values()
    config = {
        'bootstrap.servers': config_vals["BOOTSTRAP_SERVERS"],
        'security.protocol': config_vals["SECURITY_PROTOCOL"],
        'sasl.mechanism': config_vals["SASL_MECHANISM"],
        'sasl.username': config_vals["USERNAME"],
        'sasl.password': config_vals["PASSWORD"],
        'group.id': 'lmnh_consumer_group',
        'auto.offset.reset': 'earliest'
    }
    consumer = Consumer(config)
    consumer.subscribe([TOPIC])  # Subscribe to the lmnh topic

    db_conn = get_db_connection(config_vals)

    logging.info(
        "Pipeline started - consuming from Kafka and inserting to DB...")

    try:
        while True:
            msg = consumer.poll(1.0)

            if msg is None:
                continue

            if msg.error():
                logging.error(f"Kafka error: {msg.error()}")
                continue

            # Decode the message
            key = msg.key().decode('utf-8') if msg.key() else None
            value = msg.value().decode('utf-8')

            logging.info(f"Received message - Key: {key}")

            # Parse JSON
            data = json.loads(value)

            # Data cleaning
            if validate_message(data):
                cursor = db_conn.cursor()
                insert_kiosk_interaction(cursor, data)
                db_conn.commit()
                cursor.close()
                logging.info(f"✓ Inserted: {data}")

            else:
                logging.info(f"✗ Rejected: {data}")

    except KeyboardInterrupt:  # Exit loop in command terminal without red error
        logging.info("Pipeline Stopped - You probably pressed Ctrl+C")

    finally:
        consumer.close()
        logging.info("Consumer closed")
        db_conn.close()
        logging.info("Database connection closed")
