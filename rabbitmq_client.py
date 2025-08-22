# rabbitmq_client.py

import os
import json
import threading
import time
import pika
from PyQt5.QtCore import QObject, pyqtSignal


class RabbitMQClient(QObject):
    """
    Handles RabbitMQ connection and communication in a separate thread.
    Emits signals to communicate with the main GUI thread in a thread-safe manner.
    """
    # Signals to communicate with the MainWindow
    connection_status_changed = pyqtSignal(str)
    message_received = pyqtSignal(dict)
    connection_failed_permanently = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._config = self._load_config()
        self._connection = None
        self._channel = None
        self._closing = False
        self._thread = None

        if not self._config:
            # If config fails to load, don't proceed.
            self.is_configured = False
            return

        self.is_configured = True
        self.connection_string = self._config.get("RabbitMqConnectionString")
        self.exchange_name = self._config.get("RabbitMqListener", {}).get("ExchangeName")

    def _load_config(self) -> dict:
        """Loads RabbitMQ configuration from the system environment variable."""
        config_json = os.environ.get("CD4_MESSAGE_BUS")
        if not config_json:
            print("Error: CD4_MESSAGE_BUS environment variable not set.")
            return None
        try:
            return json.loads(config_json)
        except json.JSONDecodeError as e:
            print(f"Error decoding CD4_MESSAGE_BUS JSON: {e}")
            return None

    def start(self):
        """Starts the RabbitMQ client in a background thread."""
        if not self.is_configured:
            self.connection_status_changed.emit("Configuration Error")
            return

        self._closing = False
        if not self._thread or not self._thread.is_alive():
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()

    def stop(self):
        """Stops the RabbitMQ client."""
        if not self.is_configured or not self._thread or not self._thread.is_alive():
            return

        self._closing = True
        if self._connection and self._connection.is_open:
            self._connection.add_callback_threadsafe(self._connection.close)
        print("RabbitMQ client stopping.")

    def _on_message(self, channel, method, properties, body):
        """Callback executed when a message is received."""
        try:
            message_str = body.decode('utf-8')
            message_data = json.loads(message_str)
            event_type = message_data.get("EventType")

            # Filter for only the events we care about
            if event_type in ["SampleAcceptedEvent", "SampleValidatedEvent"]:
                self.message_received.emit(message_data)
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            print(f"Failed to decode or parse message: {e}")

    def _run(self):
        """The main run loop for the client, including reconnection logic."""
        reconnect_attempts = 0
        max_retries = 10

        while not self._closing:
            try:
                self.connection_status_changed.emit("Connecting...")
                self._connection = pika.BlockingConnection(pika.URLParameters(self.connection_string))
                self._channel = self._connection.channel()

                # Declare the fanout exchange
                exchange_cfg = self._config.get("RabbitMqListener", {})
                self._channel.exchange_declare(
                    exchange=self.exchange_name,
                    exchange_type=exchange_cfg.get("ExchangeType", "fanout"),
                    durable=exchange_cfg.get("Durable", True)
                )

                # Declare an exclusive, auto-deleting queue
                result = self._channel.queue_declare(queue='', exclusive=True)
                queue_name = result.method.queue

                self._channel.queue_bind(exchange=self.exchange_name, queue=queue_name)

                print(f"RabbitMQ connected. Listening to exchange '{self.exchange_name}' on queue '{queue_name}'.")
                self.connection_status_changed.emit("Connected")
                reconnect_attempts = 0  # Reset attempts on successful connection

                self._channel.basic_consume(
                    queue=queue_name,
                    on_message_callback=self._on_message,
                    auto_ack=True
                )
                self._channel.start_consuming()

            except (pika.exceptions.AMQPConnectionError, pika.exceptions.StreamLostError) as e:
                print(f"Connection error: {e}")
                if self._closing:
                    break

                reconnect_attempts += 1
                if reconnect_attempts > max_retries:
                    print(f"Failed to reconnect after {max_retries} attempts.")
                    self.connection_status_changed.emit("Disconnected (Failed)")
                    self.connection_failed_permanently.emit()
                    break  # Exit the reconnect loop

                # Exponential backoff
                delay = min(2 ** reconnect_attempts, 60)  # Cap delay at 60 seconds
                self.connection_status_changed.emit(f"Disconnected. Retrying in {delay}s...")
                time.sleep(delay)

            except Exception as e:
                print(f"An unexpected error occurred in RabbitMQ thread: {e}")
                time.sleep(5)  # Wait before retrying on unknown errors

        if self._connection and self._connection.is_open:
            self._connection.close()
        print("RabbitMQ thread has stopped.")