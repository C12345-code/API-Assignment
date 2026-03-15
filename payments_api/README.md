# Payments API

A fake payment server built test-first using FastAPI and pytest, following TDD principles throughout.

---

## Setup

**Requirements:** Python 3.10+

```bash
# Clone the repo
git clone <your-repo-url>
cd payments_api

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## Running the Server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

---

## Running the Tests

```bash
pytest tests/ -v
```

Expected output: **60+ tests, all passing**.

---

## Project Structure

```
payments_api/
├── app/
│   ├── main.py                        # FastAPI app entry point
│   ├── utils/
│   │   ├── validators.py              # Task 1 — pure validation helpers
│   │   └── constants.py              # STATUS constants object
│   ├── services/
│   │   └── payment_service.py        # Task 2 — business logic, injected repo
│   ├── repos/
│   │   └── fake_payment_repo.py      # Task 3 — in-memory FakeRepository
│   └── routes/
│       ├── customers.py              # Task 4 — HTTP route handlers
│       ├── payments.py
│       └── refunds.py
├── tests/
│   ├── unit/
│   │   ├── test_validators.py        # Task 1 — 16 validator unit tests
│   │   └── test_fake_repo.py         # Task 3a — 8 FakeRepository tests
│   ├── services/
│   │   └── test_payment_service.py   # Task 2 — 22 service tests + stub + spy
│   └── routes/
│       ├── test_customers.py         # Task 4 — route tests
│       ├── test_payments.py
│       ├── test_refunds.py
│       └── test_edge_cases.py        # Task 5 — boundary, 404, 500, input variation
├── requirements.txt
├── .gitignore
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Description | Returns |
|--------|----------|-------------|---------|
| POST | `/customers` | Create a new customer | 201 / 400 |
| GET | `/customers/:id` | Get one customer by ID | 200 / 404 |
| GET | `/customers/:id/payments` | List all payments for a customer | 200 / 404 |
| POST | `/payments` | Create a charge (status: pending) | 201 / 400 |
| GET | `/payments/:id` | Get one payment by ID | 200 / 404 |
| POST | `/payments/:id/capture` | Capture a pending payment → succeeded | 200 / 404 / 409 |
| POST | `/payments/:id/fail` | Fail a pending payment → failed | 200 / 404 / 409 |
| POST | `/refunds` | Create a refund against a payment | 201 / 400 / 422 |
| GET | `/refunds/:id` | Get one refund by ID | 200 / 404 |
| GET | `/payments` | List all payments | 200 |

---

## Key Design Decisions

- **Amounts are integers** (pence/cents). £29.99 is stored as `2999`. Decimals are rejected at the validation layer.
- **STATUS constants** are extracted to `app/utils/constants.py` — no raw strings like `"pending"` scattered through the code.
- **Three-layer architecture**: Routes handle HTTP; Service handles business rules; Repository handles data access.
- **Dependency injection**: `PaymentService` receives a `FakePaymentRepository` — no real database is used anywhere, including in tests.
- **Route tests mock the service** — they only verify HTTP behaviour (status codes, response shape, mock assertions).
- **Payment failures are audit-logged** — `logger.warn` is called on every `fail()`. The spy test verifies this without replacing logger behaviour.
- **500 errors never expose internals** — all unhandled exceptions return `{"error": "Something went wrong"}` only.

---

## Reflection

This assignment reinforced that TDD is not just about testing — it's a design discipline. Writing tests first forced clearer thinking about what each function should do before touching implementation. The Red-Green-Refactor cycle made refactoring safe: extracting `_transition_status()` and the `STATUS` constants object were straightforward because every behaviour was already covered by passing tests.

The most valuable insight was the separation between the three test strategies: pure unit tests for validators (no dependencies at all), injected-fake tests for the service layer (business logic in isolation), and mock-service tests for routes (HTTP concerns only). Each layer tests exactly what it owns — nothing more.

The spy test for audit logging was a good reminder that not everything worth testing is a return value. Side effects like logging are real behaviour that production systems depend on.
