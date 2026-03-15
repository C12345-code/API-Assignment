import logging
from app.utils.validators import validate_amount, validate_currency, validate_email, generate_id
from app.utils.constants import STATUS

logger = logging.getLogger(__name__)


class PaymentService:
    def __init__(self, repo):
        self.repo = repo

    def create_customer(self, name: str, email: str) -> dict:
        if not name or not isinstance(name, str) or not name.strip():
            raise ValueError("Name is required")
        if len(name) > 100:
            raise ValueError("Name too long")
        if not validate_email(email):
            raise ValueError("Invalid email")
        if self.repo.find_customer_by_email(email) is not None:
            raise ValueError("Email already exists")

        customer = {
            "id": generate_id("cus"),
            "name": name,
            "email": email,
        }
        return self.repo.save_customer(customer)

    def create_payment(self, customer_id: str, amount, currency: str) -> dict:
        if self.repo.find_customer_by_id(customer_id) is None:
            raise ValueError("Customer not found")
        if not validate_amount(amount):
            raise ValueError("Invalid amount")
        if not validate_currency(currency):
            raise ValueError("Invalid currency")

        payment = {
            "id": generate_id("pay"),
            "customerId": customer_id,
            "amount": amount,
            "currency": currency,
            "status": STATUS.PENDING,
        }
        return self.repo.save_payment(payment)

    def _transition_status(self, payment: dict, new_status: str) -> dict:
        payment["status"] = new_status
        return self.repo.save_payment(payment)

    def capture(self, payment_id: str) -> dict:
        payment = self.repo.find_payment_by_id(payment_id)
        if payment is None:
            raise ValueError("Payment not found")
        if payment["status"] != STATUS.PENDING:
            raise ValueError("Cannot capture")
        return self._transition_status(payment, STATUS.SUCCEEDED)

    def fail(self, payment_id: str) -> dict:
        payment = self.repo.find_payment_by_id(payment_id)
        if payment is None:
            raise ValueError("Payment not found")
        if payment["status"] != STATUS.PENDING:
            raise ValueError("Cannot fail")
        logger.warn(f"Payment {payment_id} failed")
        return self._transition_status(payment, STATUS.FAILED)

    def refund(self, payment_id: str, amount) -> dict:
        payment = self.repo.find_payment_by_id(payment_id)
        if payment is None:
            raise ValueError("Payment not found")
        if payment["status"] != STATUS.SUCCEEDED:
            raise ValueError("Cannot refund")
        if not validate_amount(amount):
            raise ValueError("Invalid amount")

        existing_refunds = self.repo.find_refunds_by_payment(payment_id)
        total_refunded = sum(r["amount"] for r in existing_refunds)
        if total_refunded + amount > payment["amount"]:
            raise ValueError("Refund exceeds payment amount")

        refund = {
            "id": generate_id("ref"),
            "paymentId": payment_id,
            "amount": amount,
            "status": STATUS.SUCCEEDED,
        }
        return self.repo.save_refund(refund)

    def get_payment(self, id: str) -> dict:
        payment = self.repo.find_payment_by_id(id)
        if payment is None:
            raise ValueError("Payment not found")
        return payment

    def get_customer(self, id: str) -> dict:
        customer = self.repo.find_customer_by_id(id)
        if customer is None:
            raise ValueError("Customer not found")
        return customer

    def get_payments_for_customer(self, customer_id: str) -> list:
        if self.repo.find_customer_by_id(customer_id) is None:
            raise ValueError("Customer not found")
        return self.repo.find_payments_by_customer(customer_id)

    def get_refund(self, id: str) -> dict:
        refund = self.repo.find_refund_by_id(id)
        if refund is None:
            raise ValueError("Refund not found")
        return refund

    def get_all_payments(self) -> list:
        return self.repo.find_all_payments()
