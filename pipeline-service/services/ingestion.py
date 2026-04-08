"""
Data ingestion service.
Fetches customer data from the Flask mock server and upserts into PostgreSQL
using the dlt (data load tool) library.
"""

import os
import logging
import httpx
import dlt
from dlt.destinations import postgres

logger = logging.getLogger(__name__)

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL", "http://mock-server:5000")
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@postgres:5432/customer_db"
)


def fetch_all_customers() -> list[dict]:
    """
    Fetch all customers from the Flask mock server,
    automatically handling pagination.
    """
    all_customers = []
    page = 1
    limit = 10

    while True:
        url = f"{MOCK_SERVER_URL}/api/customers?page={page}&limit={limit}"
        logger.info(f"Fetching page {page} from {url}")

        response = httpx.get(url, timeout=30.0)
        response.raise_for_status()
        data = response.json()

        customers = data.get("data", [])
        total = data.get("total", 0)

        if not customers:
            break

        all_customers.extend(customers)

        # Check if we've fetched all records
        if len(all_customers) >= total:
            break

        page += 1

    logger.info(f"Fetched {len(all_customers)} total customers")
    return all_customers


def ingest_customers() -> int:
    """
    Fetch all customers from Flask and load into PostgreSQL using dlt.
    Uses merge (upsert) write disposition with customer_id as the primary key.
    Returns the number of records processed.
    """
    customers = fetch_all_customers()

    if not customers:
        logger.warning("No customers fetched from mock server")
        return 0

    # Create a dlt pipeline targeting PostgreSQL
    pipeline = dlt.pipeline(
        pipeline_name="customer_ingestion",
        destination=postgres(credentials=DATABASE_URL),
        dataset_name="public",
    )

    # Run the pipeline with merge (upsert) write disposition
    load_info = pipeline.run(
        customers,
        table_name="customers",
        write_disposition="merge",
        primary_key="customer_id",
    )

    logger.info(f"dlt load info: {load_info}")
    return len(customers)
