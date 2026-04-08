# Customer Data Pipeline

A data ingestion pipeline built with **Flask**, **FastAPI**, and **PostgreSQL**, orchestrated via **Docker Compose**.

## Architecture

```
Flask (JSON) → FastAPI (Ingest) → PostgreSQL → API Response
```

| Service | Port | Description |
|---------|------|-------------|
| **mock-server** (Flask) | 5000 | Serves mock customer data from a JSON file |
| **pipeline-service** (FastAPI) | 8000 | Ingests data from Flask into PostgreSQL, serves stored data |
| **postgres** (PostgreSQL 15) | 5432 | Persistent data storage |

## Prerequisites

- Docker Desktop (running)
- Docker Compose

## Quick Start

```bash
# Start all services
docker-compose up -d

# Check service health
docker-compose ps

# View logs
docker-compose logs -f
```

## API Endpoints

### Flask Mock Server (port 5000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/customers` | GET | Paginated customer list (`?page=1&limit=10`) |
| `/api/customers/{id}` | GET | Single customer by ID |

### FastAPI Pipeline Service (port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/ingest` | POST | Trigger data ingestion from Flask → PostgreSQL |
| `/api/customers` | GET | Paginated customers from DB (`?page=1&limit=10`) |
| `/api/customers/{id}` | GET | Single customer by ID from DB |

## Testing

```bash
# 1. Test Flask mock server
curl http://localhost:5000/api/customers?page=1&limit=5

# 2. Trigger data ingestion
curl -X POST http://localhost:8000/api/ingest

# 3. Query ingested data
curl http://localhost:8000/api/customers?page=1&limit=5

# 4. Get single customer
curl http://localhost:8000/api/customers/CUST001
```

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py                  # Flask application
│   ├── data/customers.json     # Mock customer data (25 records)
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py                 # FastAPI application
    ├── models/customer.py      # SQLAlchemy model
    ├── services/ingestion.py   # dlt-based ingestion service
    ├── database.py             # Database configuration
    ├── Dockerfile
    └── requirements.txt
```

## Data Schema

The `customers` table:

| Column | Type | Constraints |
|--------|------|-------------|
| `customer_id` | VARCHAR(50) | PRIMARY KEY |
| `first_name` | VARCHAR(100) | NOT NULL |
| `last_name` | VARCHAR(100) | NOT NULL |
| `email` | VARCHAR(255) | NOT NULL |
| `phone` | VARCHAR(20) | - |
| `address` | TEXT | - |
| `date_of_birth` | DATE | - |
| `account_balance` | DECIMAL(15,2) | - |
| `created_at` | TIMESTAMP | - |

## Cleanup

```bash
docker-compose down -v
```
