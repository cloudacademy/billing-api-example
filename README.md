# billing-api

Simple Billing API for MCP demonstration.

The repo gives you a lightweight FastAPI service with in-memory data stores for customers, invoices, and payments. You can start the server with uvicorn, create customers, issue invoices, record payments, and query the current state without any external dependencies.

## Getting Started

1. Create and activate a virtual environment:

    ```bash
    python -m venv .venv
    source .venv/bin/activate
    ```

1. Install the dependencies:

    ```bash
    pip install -r requirements.txt
    ```

1. Start the API server:

    ```bash
    uvicorn app.main:app --reload
    ```

1. Create a customer:

    ```bash
    curl -X POST http://localhost:8000/customers \
      -H "Content-Type: application/json" \
      -d '{"name": "Example Customer", "email": "customer@example.com"}'
    ```

1. Issue an invoice for that customer:

    ```bash
    curl -X POST http://localhost:8000/invoices \
      -H "Content-Type: application/json" \
      -d '{"customer_id": 1, "amount": 120.0, "currency": "USD", "due_date": "2024-12-31"}'
    ```

1. Record a payment against the invoice:

    ```bash
    curl -X POST http://localhost:8000/payments \
      -H "Content-Type: application/json" \
      -d '{"invoice_id": 1, "amount": 120.0}'
    ```

1. Retrieve the current invoices:

    ```bash
    curl http://localhost:8000/invoices
    ```
