from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pika
import json
import os

app = FastAPI()

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")
QUEUE_NAME = "user_activity_events"


class UserActivityEvent(BaseModel):
    user_id: int
    event_type: str
    timestamp: str
    metadata: dict


def publish_event(event):
    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=RABBITMQ_HOST)
        )
        channel = connection.channel()

        channel.queue_declare(queue=QUEUE_NAME, durable=True)

        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=json.dumps(event),
            properties=pika.BasicProperties(delivery_mode=2)
        )

        connection.close()

    except Exception as e:
        raise Exception(str(e))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v1/events/track", status_code=202)
def track_event(event: UserActivityEvent):
    try:
        publish_event(event.dict())
        return {"message": "Event queued"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))