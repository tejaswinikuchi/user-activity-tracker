import pika
import mysql.connector
import json
import os
import time
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
MYSQL_HOST = os.getenv("MYSQL_HOST", "mysql")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "root_password")
MYSQL_DB = os.getenv("MYSQL_DB", "user_activity_db")

QUEUE_NAME = "user_activity_events"


def connect_db():
    while True:
        try:
            conn = mysql.connector.connect(
                host=MYSQL_HOST,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                database=MYSQL_DB
            )
            return conn
        except Exception as e:
            print("Waiting for MySQL...", e)
            time.sleep(5)


db = connect_db()
cursor = db.cursor()


def callback(ch, method, properties, body):
    try:
        event = json.loads(body)

        query = """
        INSERT INTO user_activities (user_id, event_type, timestamp, metadata)
        VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                event["user_id"],
                event["event_type"],
                event["timestamp"],
                json.dumps(event["metadata"])
            )
        )

        db.commit()

        print("Event stored:", event)

        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        print("Error processing message:", e)
        ch.basic_ack(delivery_tag=method.delivery_tag)


def start_consumer():
    while True:
        try:
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST)
            )

            channel = connection.channel()
            channel.queue_declare(queue=QUEUE_NAME, durable=True)

            channel.basic_consume(
                queue=QUEUE_NAME,
                on_message_callback=callback
            )

            print("Waiting for events...")
            channel.start_consuming()

        except Exception as e:
            print("RabbitMQ connection failed:", e)
            time.sleep(5)


#  Health Server
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")


def start_health_server():
    server = HTTPServer(("0.0.0.0", 8001), HealthHandler)
    print("Health server running on port 8001")
    server.serve_forever()


if __name__ == "__main__":
    threading.Thread(target=start_health_server).start()
    start_consumer()