"""
FastAPI Pipeline Service - Data Ingestion & Customer API
Ingests customer data from the Flask mock server into PostgreSQL
and exposes API endpoints to query the stored data.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db, init_db
from models.customer import Customer
from services.ingestion import ingest_customers

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize the database on startup."""
    logger.info("Initializing database tables...")
    init_db()
    logger.info("Database initialized successfully")
    yield


app = FastAPI(
    title="Customer Data Pipeline",
    description="FastAPI service for ingesting and querying customer data",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/api/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "pipeline-service"}


@app.post("/api/ingest")
def ingest_data():
    """
    Trigger data ingestion from the Flask mock server.
    Fetches all customer data (handling pagination) and upserts into PostgreSQL.
    """
    try:
        records_processed = ingest_customers()
        return {
            "status": "success",
            "records_processed": records_processed
        }
    except Exception as e:
        logger.error(f"Ingestion failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}"
        )


@app.get("/api/customers")
def get_customers(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
):
    """
    Get paginated list of customers from the database.
    """
    total = db.query(func.count(Customer.customer_id)).scalar()
    offset = (page - 1) * limit

    customers = (
        db.query(Customer)
        .order_by(Customer.customer_id)
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "data": [c.to_dict() for c in customers],
        "total": total,
        "page": page,
        "limit": limit
    }


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    """Get a single customer by ID."""
    customer = (
        db.query(Customer)
        .filter(Customer.customer_id == customer_id)
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail=f"Customer with id '{customer_id}' not found"
        )

    return {"data": customer.to_dict()}
