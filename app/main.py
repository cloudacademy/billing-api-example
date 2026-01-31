from datetime import datetime
from typing import Dict, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, PositiveFloat, PositiveInt, constr

app = FastAPI(title="Billing API", version="0.1.0")


class CustomerCreate(BaseModel):
    name: constr(strip_whitespace=True, min_length=1)
    email: constr(strip_whitespace=True, min_length=5)


class Customer(CustomerCreate):
    id: PositiveInt
    created_at: datetime


class InvoiceCreate(BaseModel):
    customer_id: PositiveInt
    amount: PositiveFloat
    currency: constr(to_lower=True, min_length=3, max_length=3) = Field(
        default="usd", description="Three-letter ISO currency code"
    )
    due_date: constr(strip_whitespace=True, min_length=1)


class Invoice(BaseModel):
    id: PositiveInt
    customer_id: PositiveInt
    amount: PositiveFloat
    currency: constr(to_lower=True, min_length=3, max_length=3)
    due_date: str
    status: constr(strip_whitespace=True, min_length=4)
    issued_at: datetime
    paid_amount: float


class PaymentCreate(BaseModel):
    invoice_id: PositiveInt
    amount: PositiveFloat


class Payment(BaseModel):
    id: PositiveInt
    invoice_id: PositiveInt
    amount: PositiveFloat
    recorded_at: datetime


customers: Dict[int, Customer] = {}
invoices: Dict[int, Invoice] = {}
payments: Dict[int, Payment] = {}


# Simple in-memory counters for predictable IDs
customer_sequence = 1
invoice_sequence = 1
payment_sequence = 1


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "version": app.version}


@app.post("/customers", response_model=Customer)
def create_customer(payload: CustomerCreate) -> Customer:
    global customer_sequence

    customer = Customer(
        id=customer_sequence,
        name=payload.name,
        email=payload.email,
        created_at=datetime.utcnow(),
    )
    customers[customer.id] = customer
    customer_sequence += 1
    return customer


@app.get("/customers", response_model=List[Customer])
def list_customers() -> List[Customer]:
    return list(customers.values())


@app.get("/customers/{customer_id}", response_model=Customer)
def get_customer(customer_id: int) -> Customer:
    if customer_id not in customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customers[customer_id]


@app.post("/invoices", response_model=Invoice)
def create_invoice(payload: InvoiceCreate) -> Invoice:
    global invoice_sequence

    if payload.customer_id not in customers:
        raise HTTPException(status_code=404, detail="Customer not found")

    invoice = Invoice(
        id=invoice_sequence,
        customer_id=payload.customer_id,
        amount=payload.amount,
        currency=payload.currency,
        due_date=payload.due_date,
        status="pending",
        issued_at=datetime.utcnow(),
        paid_amount=0.0,
    )
    invoices[invoice.id] = invoice
    invoice_sequence += 1
    return invoice


@app.get("/invoices", response_model=List[Invoice])
def list_invoices() -> List[Invoice]:
    return list(invoices.values())


@app.get("/invoices/{invoice_id}", response_model=Invoice)
def get_invoice(invoice_id: int) -> Invoice:
    if invoice_id not in invoices:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoices[invoice_id]


@app.post("/payments", response_model=Payment)
def record_payment(payload: PaymentCreate) -> Payment:
    global payment_sequence

    if payload.invoice_id not in invoices:
        raise HTTPException(status_code=404, detail="Invoice not found")

    payment = Payment(
        id=payment_sequence,
        invoice_id=payload.invoice_id,
        amount=payload.amount,
        recorded_at=datetime.utcnow(),
    )
    payments[payment.id] = payment
    payment_sequence += 1

    invoice = invoices[payload.invoice_id]
    invoice.paid_amount += payload.amount
    invoice.status = "paid" if invoice.paid_amount >= invoice.amount else "partial"
    invoices[invoice.id] = invoice

    return payment
