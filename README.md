# Event-Driven User Activity Tracking System

##  Overview

This project implements a **scalable event-driven backend system** to track user activities such as page views, logins, and other interactions.

Instead of directly storing data through the API, this system uses an **asynchronous architecture** where events are first sent to a message queue and then processed independently. This approach improves system performance, scalability, and reliability.

The system is built using:

* **FastAPI** (Producer API)
* **RabbitMQ** (Message Broker)
* **Python Consumer Service**
* **MySQL Database**
* **Docker Compose** (for orchestration)

---

##  Architecture

The system follows an **event-driven architecture**:

Client → Producer API → RabbitMQ Queue → Consumer Service → MySQL Database

### How it works:

1. The client sends an event to the API.
2. The API validates the request and immediately pushes it to RabbitMQ.
3. The Consumer service listens to the queue.
4. Each event is processed and stored in the database.

This ensures that the API remains fast and does not wait for database operations.

---

##  Why Event-Driven Architecture?

I chose this approach because:

* It **decouples services**, making them independent
* It supports **asynchronous processing**
* It improves **scalability** (consumer can scale separately)
* It prevents API delays during heavy load

---

##  API Endpoints

### 1. Health Check

```
GET /health
```

Used to verify if the service is running.

---

### 2. Track User Event

```
POST /api/v1/events/track
```

### Sample Request:

```json
{
  "user_id": 101,
  "event_type": "page_view",
  "timestamp": "2026-03-20T10:00:00",
  "metadata": {
    "page": "home"
  }
}
```

### Response:

```
202 Accepted
{
  "message": "Event queued"
}
```

---

##  Database Schema

```sql
CREATE TABLE user_activities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    timestamp DATETIME NOT NULL,
    metadata JSON
);
```

---

##  Docker Setup

All services are containerized and managed using Docker Compose.

### Run the project:

```bash
docker-compose up --build
```

---

##  Testing the Application

1. Open Swagger UI:

```
http://localhost:8000/docs
```

2. Use the `POST /api/v1/events/track` endpoint

3. Verify database:

```bash
docker exec -it user-activity-tracker-mysql-1 mysql -uroot -proot_password
```

```sql
USE user_activity_db;
SELECT * FROM user_activities;
```

---

##  Environment Variables

All configurations are managed through environment variables:

* RabbitMQ host and port
* MySQL credentials
* Database name

Refer to `.env.example` for details.

---

##  Error Handling

* **Producer API**

  * Validates input using Pydantic
  * Returns `400 Bad Request` for invalid data

* **Consumer Service**

  * Uses try-catch to handle failures
  * Logs errors without crashing
  * Ensures continuous processing

---

##  Key Features

* Asynchronous event processing
* Clean separation of concerns
* Scalable architecture
* Docker-based deployment
* JSON-based flexible metadata storage

---

##  Challenges Faced

One of the main challenges was handling service communication inside Docker, especially ensuring proper connectivity between RabbitMQ, MySQL, and the services.

Another challenge was debugging asynchronous flows, since failures do not appear immediately like in synchronous systems. Logging helped in tracing event flow.

---

##  Future Improvements

* Add retry mechanism for failed events
* Implement Dead Letter Queue (DLQ)
* Add authentication and rate limiting
* Improve logging using structured logging tools

---

## Conclusion

This project demonstrates how real-world systems handle large-scale event processing using message queues. It helped me understand asynchronous workflows, service decoupling, and distributed system design.

---

