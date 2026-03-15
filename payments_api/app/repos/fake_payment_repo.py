from typing import Optional


class FakePaymentRepository:
    def __init__(self):
        self._customers = {}
        self._payments = {}
        self._refunds = {}

    def save_customer(self, customer: dict) -> dict:
        self._customers[customer["id"]] = customer
        return customer

    def find_customer_by_id(self, id: str) -> Optional[dict]:
        return self._customers.get(id, None)

    def find_customer_by_email(self, email: str) -> Optional[dict]:
        for customer in self._customers.values():
            if customer["email"] == email:
                return customer
        return None

    def save_payment(self, payment: dict) -> dict:
        self._payments[payment["id"]] = payment
        return payment

    def find_payment_by_id(self, id: str) -> Optional[dict]:
        return self._payments.get(id, None)

    def find_payments_by_customer(self, customer_id: str) -> list:
        return [p for p in self._payments.values() if p["customerId"] == customer_id]

    def save_refund(self, refund: dict) -> dict:
        self._refunds[refund["id"]] = refund
        return refund

    def find_refund_by_id(self, id: str) -> Optional[dict]:
        return self._refunds.get(id, None)

    def find_refunds_by_payment(self, payment_id: str) -> list:
        return [r for r in self._refunds.values() if r["paymentId"] == payment_id]

    def find_all_payments(self) -> list:
        return list(self._payments.values())

    def clear(self):
        self._customers = {}
        self._payments = {}
        self._refunds = {}
