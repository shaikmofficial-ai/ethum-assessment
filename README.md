# ETHUM Dev Intern Technical Assessment

**Author:** Shaik Abdulla

This repository contains my solutions for the four tasks given in the ETHUM Automation and AI Engineering internship assessment. All four tasks are implemented using Python.

## Project Structure

```text
ethum-assessment/
├── task1/
├── task2/
├── task3/
├── task4/
├── .gitignore
└── README.md
```

---

## Task 1 - Rebuild the Word

### Description

This task reconstructs a hidden word from a list of letter ordering rules. It also detects invalid rules, circular connections, conflicting connections and disconnected words.

### Approach

I used two dictionaries to store the successor and predecessor of each letter. A set collects all unique letters. The program identifies the starting letter and follows its successors to reconstruct the word.

### How to Run Tests

From the main project folder:

```bash
cd task1
python -m unittest -v
```

### Complexity

- Time complexity: O(n)
- Space complexity: O(1), since there are at most 26 unique letters.

No external libraries are required.

---

## Task 2 - API Rate Limiter

### Description

This task limits the number of API requests accepted within a given time window. It returns the indices of rejected requests.

Part A handles a single rate limit, while Part B handles separate limits for multiple clients.

### Approach

I used a deque to store accepted request timestamps. Expired requests are removed from the front of the deque. For multiple clients, a dictionary stores a separate deque for each client.

Rejected requests are not added to the deque.

### How to Run Tests

From the main project folder:

```bash
cd task2
python -m unittest -v
```

### Complexity

- Time complexity: O(n)
- Space complexity: O(n) in the worst case.

### Handling Multiple Servers

I would use Redis as shared storage for request timestamps across all servers. An atomic Redis operation would check the limit and update the client's request history, preventing race conditions between simultaneous requests.

---

## Task 3 - Messy Contact Data Pipeline

### Description

This task reads contact information from a CSV file, cleans the data, validates emails and dates, removes duplicates and generates two output files.

### Approach

I used Python's CSV module to read and write data. String methods are used for normalization, regular expressions for email validation, and datetime for date validation.

Records are sorted from newest to oldest and merged using their email addresses. Missing fields in newer records are filled using older records.

### How to Run

From the main project folder:

```bash
cd task3
python pipeline.py contacts.csv
```

### Output Files

- `clean.csv`: Valid, normalized and merged contacts.
- `rejected.csv`: Invalid records with their rejection reasons.

### How to Run Tests

```bash
python -m unittest -v
```

### Handling a 5 GB File

For a large file, I would process records in batches instead of loading everything into memory. I would use SQLite to store unique contacts and maintain the latest non-empty field values based on timestamps. Rejected records would be written directly to the output file during processing.

### Assumptions

Each contact occupies one physical CSV line. Structural CSV errors use `invalid_date` as a fallback rejection reason because the assessment does not define a separate reason for malformed rows.

---

## Task 4 - Webhook Ingestion Service

### Description

This task implements a webhook ingestion service using FastAPI and SQLite.

The service receives events, prevents duplicate entries, forwards events in the background and retries failed deliveries.

### Technologies Used

- Python
- FastAPI
- SQLite
- Uvicorn
- Requests
- Threading
- Unittest

### Installation

From the main project folder:

```bash
cd task4
python -m pip install -r requirements.txt
```

### How to Run

```bash
python -m uvicorn main:app
```

The SQLite database is initialized automatically when the application starts.

Swagger documentation:

http://127.0.0.1:8000/docs

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /events | Receive and store an event |
| GET | /events/{id} | Get event details and status |
| GET | /stats | Get event statistics |

### Sample Request

```json
{
    "id": "evt_123",
    "type": "lead.created",
    "payload": {
        "name": "Shaik Abdulla"
    }
}
```

### Approach

Incoming events are validated and stored in SQLite. Duplicate events are prevented using a unique primary key and atomic insertion.

A background worker forwards pending events to the external server. Failed requests are retried using exponential backoff with random jitter, with a maximum of five recorded attempts.

Pending events remain in the database and are recovered when the application restarts.

### How to Run Tests

```bash
python -m unittest -v
```

The tests cover idempotency, concurrent requests, validation, event retrieval, successful delivery and retry logic.

HTTP responses are mocked during retry testing to simulate success and failure without depending on the external server.

### Production Improvements

1. Use PostgreSQL and a durable task queue to support multiple background workers.
2. Add API authentication, webhook signature verification and downstream idempotency keys.
3. Add structured logging, monitoring, alerts and a dead-letter queue for failed events.

### Limitations

The application currently uses a single background worker process. External delivery may be repeated if the server crashes before saving the forwarding result.

---

## AI Tool Usage

I used ChatGPT as a learning assistant to understand the requirements, develop the algorithms, debug errors and learn new concepts such as deque, CSV processing, FastAPI, background threading and mocking.

I implemented and tested the solutions step by step to understand the code and its functionality.