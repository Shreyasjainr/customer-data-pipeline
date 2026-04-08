"""
Flask Mock Server - Customer Data API
Serves customer data from a JSON file with pagination support.
"""

import json
import os
from flask import Flask, request, jsonify

app = Flask(__name__)

# Load customer data from JSON file
DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "customers.json")


def load_customers():
    """Load customers from the JSON data file."""
    with open(DATA_FILE, "r") as f:
        return json.load(f)


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "service": "mock-server"}), 200


@app.route("/api/customers", methods=["GET"])
def get_customers():
    """
    Get paginated list of customers.
    Query params:
        - page (int): Page number, default 1
        - limit (int): Items per page, default 10
    """
    customers = load_customers()

    # Parse pagination parameters
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid pagination parameters"}), 400

    if page < 1:
        page = 1
    if limit < 1:
        limit = 1

    total = len(customers)
    start = (page - 1) * limit
    end = start + limit
    paginated_data = customers[start:end]

    return jsonify({
        "data": paginated_data,
        "total": total,
        "page": page,
        "limit": limit
    }), 200


@app.route("/api/customers/<string:customer_id>", methods=["GET"])
def get_customer(customer_id):
    """Get a single customer by ID."""
    customers = load_customers()

    for customer in customers:
        if customer["customer_id"] == customer_id:
            return jsonify({"data": customer}), 200

    return jsonify({"error": f"Customer with id '{customer_id}' not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
