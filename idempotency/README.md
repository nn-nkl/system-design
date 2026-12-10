# FastAPI Idempotent Stock Data Ingestion

A stock market data ingestion API built using **FastAPI, SQLAlchemy, and PostgreSQL**.

This project demonstrates idempotent database writes, duplicate request prevention, PostgreSQL conflict handling, and transaction management.

## Problem Statement

External stock data providers may retry requests because of network failures, timeouts, or unsuccessful responses.

Repeated requests can result in duplicate database records if the ingestion API does not handle them correctly.

This project solves that problem using database-level uniqueness constraints and PostgreSQL conflict handling.

## Architecture

```text
Stock Data Provider
        |
        v
     FastAPI
        |
        v
    SQLAlchemy
        |
        v
    PostgreSQL
        |
        v
Unique Constraint + ON CONFLICT DO NOTHING
```

## Technology Stack

- Python
- FastAPI
- SQLAlchemy 2.0
- PostgreSQL
- Pydantic

## Database Design

Table: `stock_data`

| Column | Type | Constraint |
|---|---|---|
| id | Integer | Primary Key |
| identifier | String | |
| date | Date | |
| VWAP | Float | |

Unique constraint:

```sql
UNIQUE(identifier, date)
```

## Idempotency Strategy

The API uses PostgreSQL's `ON CONFLICT DO NOTHING`.

```sql
INSERT INTO stock_data(identifier, date, vwap)
VALUES ('NIFTY50', '2026-12-10', 25850.50)
ON CONFLICT (identifier, date)
DO NOTHING;
```

This ensures that repeated requests with the same identifier and date do not create duplicate records.

## API Endpoints

### Create Stock Data

`POST /indexTrackerApi`

Example request:

```json
{
  "identifier": "NIFTY50",
  "date": "2026-12-10",
  "VWAP": 25850.50
}
```

### Retrieve Stock Data

`GET /indexTrackerApi?date=2026-12-10`

## Key System Design Concepts

1. Idempotent write operations.
2. Database-level uniqueness constraints.
3. PostgreSQL conflict resolution.
4. Concurrent request handling.
5. Transaction management.

## Future Improvements

- Idempotency key implementation.
- Integration tests for concurrent requests.
- Docker-based deployment.
- Logging and monitoring.
- Batch stock data ingestion.
- API response consistency for retries.

## Learning Objective

Understand how to design reliable ingestion APIs that handle duplicate requests and concurrent database operations safely.