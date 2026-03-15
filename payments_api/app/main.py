from fastapi import FastAPI
from app.routes.customers import router as customers_router
from app.routes.payments import router as payments_router
from app.routes.refunds import router as refunds_router
from app.repos.fake_payment_repo import FakePaymentRepository
from app.services.payment_service import PaymentService

app = FastAPI(title="Payments API")

repo = FakePaymentRepository()
app.state.service = PaymentService(repo)

app.include_router(customers_router)
app.include_router(payments_router)
app.include_router(refunds_router)


@app.get("/health")
def health():
    return {"status": "ok"}
