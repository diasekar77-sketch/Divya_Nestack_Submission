
# Webhook Delivery Engine – Nestack Assessment

A custom-built backend service and background worker designed to handle reliable webhook ingestion, HTTP delivery, scheduled retries, HMAC-SHA256 signature verification, and delivery inspection without relying on external task queue brokers.

## Live Deployment

- **Live Application:** https://divya-nestack-submission-1.onrender.com
- **API Documentation (ReDoc):** https://divya-nestack-submission-1.onrender.com/redoc
- **Interactive API Documentation (Swagger):** https://divya-nestack-submission-1.onrender.com/docs

> Note: The deployment links should be tested before submission. The API documentation pages depend on the corresponding endpoints being enabled in the deployed application.

## Project Overview

The Webhook Delivery Engine is a backend application that processes webhook events and manages delivery attempts using a custom background worker and persistent SQLite storage.

### Key Features

- Webhook event ingestion through an API.
- HTTP POST delivery to configured webhook endpoints.
- Custom background worker for delivery processing.
- Scheduled retries for failed webhook deliveries.
- Persistent event and delivery-attempt tracking using SQLite.
- HMAC-SHA256 signature generation and verification.
- Event status inspection and structured attempt logs.
- Recovery of eligible deliveries after application restarts.
- No external task queue brokers such as Celery or BullMQ.

## Architecture

The application consists of the following components.

### 1. API Server

The API server accepts incoming webhook events, stores event information, and exposes endpoints for inspecting event status and delivery attempts.

**Technology:** Python and FastAPI.

### 2. Background Delivery Worker

The background worker processes eligible events, dispatches HTTP requests, records delivery results, and schedules retries following failures.

**File:** `worker.py`

The worker uses a custom background processing loop rather than an external task queue broker.

### 3. Persistent Storage

SQLite stores webhook event information, delivery statuses, attempt history, and scheduled retry timestamps.

**Database:** `webhooks.db`

Persistent storage allows the worker to recover eligible events after restarts.

## Retry Schedule

The configured retry schedule is as follows.

| Attempt | Schedule | Description |
|---|---|---|
| Initial attempt | Immediately | First delivery attempt |
| Retry 1 | After 30 seconds | First retry following failure |
| Retry 2 | After 5 minutes | Second retry following failure |
| Retry 3 | After 30 minutes | Third and final retry |
| Dead state | After 4 total failed attempts | Event is marked as `dead` |

The engine allows a maximum of four delivery attempts: one initial attempt and three retries.

If all four attempts fail, the event transitions to the `dead` state and is no longer eligible for automatic retries.

## Prerequisites

- Python 3.10 or a compatible version supported by the project dependencies.
- pip.
- Git.
- A terminal or command prompt.

## Setup and Installation

### 1. Clone the Repository

```bash
git clone <YOUR_PRIVATE_REPOSITORY_URL>
cd <YOUR_REPOSITORY_DIRECTORY>
```

Replace the placeholders with your private repository URL and directory name.

### 2. Create a Virtual Environment

**Linux / macOS**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Ensure that `requirements.txt` includes the dependencies needed by the API server and background worker.

## Running the Application Locally

Run the API server and background worker concurrently in separate terminal windows.

### Terminal 1: API Server

```bash
uvicorn main:app --reload --port 8000
```

Local API URL:

http://localhost:8000

Interactive API documentation:

http://localhost:8000/docs

ReDoc documentation:

http://localhost:8000/redoc

### Terminal 2: Background Worker

```bash
python worker.py
```

Keep the worker running to process eligible webhook events and scheduled retries.

## HMAC Signature Verification

Every outgoing HTTP POST request includes an `X-Webhook-Signature` header containing the hexadecimal HMAC-SHA256 digest of the raw request body.

### Signing Secret

The assessment specifies the following secret:

```text
nestack_secure_webhook_secret_2026
```

For production deployments, secrets should be stored in environment variables rather than hardcoded in source files.

### Python Verification Example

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

The sender and receiver must use the same secret and the exact same raw request body to calculate the signature.

## Server Restart and Crash Recovery

The application persists event records, delivery attempts, and retry timestamps in SQLite.

After a restart, the worker checks the database for events eligible for processing, including pending events and failed events whose scheduled retry time has arrived, according to the implemented status and retry logic.

This design supports recovery after process restarts without relying exclusively on in-memory timers.

Actual delivery guarantees depend on database transactions, worker scheduling, and duplicate-delivery handling. A crash during an HTTP request may result in a duplicate delivery unless idempotency safeguards are implemented.

## Testing and API Inspection

Use the deployed API documentation to inspect available endpoints:

- **ReDoc:** https://divya-nestack-submission-1.onrender.com/redoc
- **Swagger UI:** https://divya-nestack-submission-1.onrender.com/docs

Depending on the implemented endpoints, test the following:

- Webhook event submission.
- Successful webhook delivery.
- Failed delivery and retry scheduling.
- Event status inspection.
- Delivery attempt history.
- Transition to the `dead` state after all attempts fail.

## Repository and Submission Requirements

This repository is intended for the Nestack hiring assessment.

### Repository Configuration

- **Repository Name:** `Divya_Nestack_Submission`
- **Visibility:** Private
- **README:** `README.md` in the repository root.
- **Source Code:** Include the complete application codebase.
- **ZIP Archive:** Include a ZIP file of the complete codebase, as required by the assessment.
- **Live Deployment:** https://divya-nestack-submission-1.onrender.com

### Evaluator Contributors

Add the following evaluator email addresses as collaborators to the private GitHub repository:

- bishal@nestack.com
- sannidhya@nestack.com
- sanjay@nestack.com

**Important:** Repository collaborators must be invited through GitHub's repository settings. Listing their email addresses in this README does not grant repository access.

### ZIP File Contents

The ZIP archive should contain the source code and files necessary to run the project, including:

- `main.py`
- `worker.py`
- `requirements.txt`
- `README.md`
- Any additional application modules and required configuration files.

Include other required project assets where applicable. Exclude the virtual environment, cache directories, unnecessary build artifacts, and sensitive credentials.

### Credentials

If the application requires authentication, provide the necessary evaluation credentials through the submission channel approved by the assessment team. Do not commit passwords, API keys, or production secrets to the repository.

## Project Structure

Expected high-level structure; adjust it to match the actual codebase.

```text
Divya_Nestack_Submission/
├── main.py
├── worker.py
├── requirements.txt
├── README.md
├── webhooks.db
└── ... additional project files
```

The SQLite database may be generated automatically. Do not include sensitive or personal data in a committed database or ZIP archive.

## Assessment Summary

- **Project:** Webhook Delivery Engine
- **Assessment:** Nestack
- **Primary Technologies:** Python, FastAPI, SQLite, HTTP, HMAC-SHA256
- **Deployment:** https://divya-nestack-submission-1.onrender.com
- **API Documentation:** https://divya-nestack-submission-1.onrender.com/redoc
- **Repository Visibility:** Private

---

Developed and submitted for the Nestack technical assessment.
