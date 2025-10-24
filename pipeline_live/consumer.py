"""Consumer script for reading messages from the lmnh Kafka topic."""
# pylint: disable=W1203,R0911, W0621 # Disable f-string warning and function too complex warning
import json  # For parsing JSON messages
import logging  # For logging errors and information
import re  # For regular expression operations
from dotenv import dotenv_values  # Loads environment variables from .env file
from confluent_kafka import Consumer  # Kafka consumer library


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

TOPIC = 'lmnh'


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

    logging.info("Connected to Kafka cluster. Starting to consume messages...")

    try:
        while True:
            msg = consumer.poll(1.0)

            if msg is None:
                continue

            if msg.error():
                logging.error(f"Consumer error: {msg.error()}")
                continue

            # Decode the message
            key = msg.key().decode('utf-8') if msg.key() else None
            value = msg.value().decode('utf-8')

            logging.info(f"Received message - Key: {key}")

            # Parse JSON
            data = json.loads(value)

            # Data cleaning
            if validate_message(data):
                logging.info(f"Valid message: {data}")
            else:
                logging.info(f"Invalid message discarded: {data}")

    except KeyboardInterrupt:  # Exit loop in command terminal without red error
        logging.info("Consumer stopped by user - You probably pressed Ctrl+C")

    finally:
        consumer.close()
        logging.info("Consumer closed")
