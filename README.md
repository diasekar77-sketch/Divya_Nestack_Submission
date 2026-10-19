
# Webhook Delivery Engine – Nestack Assessment

A custom-built backend service and background worker that manages reliable webhook ingestion, HTTP dispatch, scheduled retries, HMAC signature verification, and inspection endpoints without relying on external task queue brokers such as Celery or BullMQ.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Retry Schedule](#retry-schedule)
- [Prerequisites](#prerequisites)
- [Setup and Installation](#setup-and-installation)
- [Running the Application](#running-the-application)
- [HMAC Signature Verification](#hmac-signature-verification)
- [Server Restart and Crash Recovery](#server-restart-and-crash-recovery)
- [Deployment](#deployment)

## Overview

The Webhook Delivery Engine is designed to deliver webhook events reliably, record delivery attempts, and retry failed deliveries according to a predefined schedule.

### Key Features

- Webhook event ingestion through an API.
- HTTP POST dispatch to configured webhook endpoints.
- Custom background worker for processing webhook deliveries.
- Scheduled retries with configurable delays.
- SQLite-based persistent storage for events and delivery attempts.
- HMAC-SHA256 signatures for webhook payload verification.
- Event status tracking and structured attempt logs.
- Recovery of pending deliveries after application restarts.
- No external task queue brokers required.

## Architecture

The application consists of three main components:

### 1. API Server

The API server accepts incoming webhook events, stores event information in the database, and exposes endpoints for inspecting event status and delivery attempts.

**Technology:** Python and FastAPI.

### 2. Background Delivery Worker

The background worker runs independently of the API server. It retrieves eligible events from the database, dispatches HTTP requests, records the results, and schedules retries when deliveries fail.

**File:** `worker.py`

The worker uses a custom processing loop rather than external task queue systems such as Celery or BullMQ.

### 3. Persistent Storage

SQLite stores webhook events, delivery statuses, attempt history, and scheduled retry timestamps.

**Database:** `webhooks.db`

This persistent storage allows the application to resume eligible deliveries after a restart.

## Retry Schedule

Webhook delivery attempts follow the schedule below.

| Attempt | Schedule | Description |
|---|---|---|
| Initial attempt | Immediately | First delivery attempt after ingestion |
| Retry 1 | After 30 seconds | First retry following a failed delivery |
| Retry 2 | After 5 minutes | Second retry following another failure |
| Retry 3 | After 30 minutes | Third and final retry |
| Dead state | After 4 total failed attempts | Event is marked as `dead` |

The engine allows a maximum of **4 total delivery attempts**: one initial attempt and three retries.

If all four attempts fail, the event transitions to the `dead` state and is no longer eligible for automatic retries.

## Prerequisites

Ensure the following are installed:

- Python 3.10 or a compatible version supported by the project dependencies.
- pip, the Python package installer.
- Git.
- A terminal or command prompt.

## Setup and Installation

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd <YOUR_REPOSITORY_DIRECTORY>
```

Replace the placeholders with your repository URL and directory name.

### 2. Create a Virtual Environment

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (Command Prompt):**

```bat
python -m venv venv
venv\Scripts\activate
```

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Ensure that `requirements.txt` contains all dependencies required by the API server and worker.

## Running the Application

The API server and background worker must run concurrently in separate terminal windows.

### Terminal 1: Start the API Server

Activate the virtual environment and execute:

```bash
uvicorn main:app --reload --port 8000
```

The API server will be available at:

- **API Base URL:** http://localhost:8000
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

The documentation interfaces are available if enabled by the FastAPI application.

### Terminal 2: Start the Background Worker

Activate the same virtual environment and execute:

```bash
python worker.py
```

The worker will process eligible webhook events and handle scheduled retries according to the implementation.

Keep both processes running while testing webhook delivery.

## HMAC Signature Verification

Every outgoing HTTP POST request includes an `X-Webhook-Signature` header containing the hexadecimal HMAC-SHA256 digest of the raw request body.

### Configuration

The assessment specifies the following webhook signing secret:

```text
nestack_secure_webhook_secret_2026
```

For production deployments, store the signing secret in an environment variable rather than hardcoding it in source code.

### Python Verification Example

The following example verifies an incoming webhook signature using the raw request body.

```python
import hashlib
import hmac

WEBHOOK_SECRET = "nestack_secure_webhook_secret_2026"


def verify_webhook(body_bytes: bytes, received_sig: str) -> bool:
    computed = hmac.new(
        WEBHOOK_SECRET.encode("utf-8"),
        body_bytes,
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(computed, received_sig)
```

The verification process:

1. Reads the original request body as bytes.
2. Computes the HMAC-SHA256 digest using the shared secret.
3. Compares the computed signature with the received signature using `hmac.compare_digest`.
4. Accepts the signature only when the values match.

**Important:** The sender and receiver must use the same secret and the exact same raw request body when calculating the signature.

## Server Restart and Crash Recovery

The application uses SQLite to persist event information, delivery attempts, and scheduled retry timestamps.

When the API server or background worker restarts, the stored information remains available.

On startup, the worker checks the database for events eligible for processing, including:

- Events in `pending` status.
- Failed events whose scheduled retry time has arrived, according to the application's status and retry logic.

The worker can then resume eligible deliveries without depending on an in-memory retry timer.

This approach improves resilience against process restarts and helps prevent events from being lost during normal application recovery.

Actual delivery guarantees depend on the database transactions, worker scheduling logic, and handling of concurrent attempts. A crash during an HTTP request can result in a duplicate delivery unless additional idempotency safeguards are implemented.

## API Inspection and Testing

Use the FastAPI Swagger interface to inspect the available endpoints:

```text
http://localhost:8000/docs
```

Depending on the endpoints implemented in the project, you can use the API to:

- Submit webhook events.
- Inspect event delivery status.
- Review delivery attempt history.
- Test delivery failures and retry behavior.

Use a reachable test endpoint to verify successful delivery, and an intentionally failing endpoint to test retry scheduling and the final `dead` state.

## Deployment

**Live Deployment URL:** [Add your deployed application URL here]

Replace the placeholder with the actual deployment URL before submitting the assessment.

If the application has not been deployed, leave the deployment status clearly marked as pending rather than providing a nonfunctional URL.

## Project Structure

The following is the expected high-level structure based on the application files described in this README. Adjust it to match your actual repository.

```text
webhook-delivery-engine/
├── main.py
├── worker.py
├── requirements.txt
├── webhooks.db
└── README.md
```

The SQLite database may be generated automatically when the application starts. Do not commit a database containing sensitive or personal data to a public repository.

## Assessment Notes

- No external task queue broker is required.
- Delivery attempts and retry scheduling are backed by persistent storage.
- Webhook signatures use HMAC-SHA256.
- Failed events are retried according to the configured schedule.
- Events that exhaust all four attempts are marked as `dead`.
- The deployment URL and project structure should be updated to reflect the actual implementation.

---

**Project:** Webhook Delivery Engine  
**Assessment:** Nestack  
**Primary Technologies:** Python, FastAPI, SQLite, HTTP, HMAC-SHA256