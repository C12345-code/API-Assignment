import pytest
from app.repos.fake_payment_repo import FakePaymentRepository


@pytest.fixture
def repo():
    r = FakePaymentRepository()
    yield r
    r.clear()


class TestFakePaymentRepository:
    def test_save_customer_stores_customer_so_find_by_id_returns_it(self, repo):
        customer = {"id": "cus_1", "name": "Alice", "email": "alice@example.com"}
        repo.save_customer(customer)
        assert repo.find_customer_by_id("cus_1") == customer

    def test_find_customer_by_id_returns_none_for_unknown_id(self, repo):
        assert repo.find_customer_by_id("unknown") is None

    def test_find_customer_by_email_returns_customer_when_email_matches(self, repo):
        customer = {"id": "cus_1", "name": "Alice", "email": "alice@example.com"}
        repo.save_customer(customer)
        assert repo.find_customer_by_email("alice@example.com") == customer

    def test_find_customer_by_email_returns_none_when_email_does_not_match(self, repo):
        assert repo.find_customer_by_email("notfound@example.com") is None

    def test_save_payment_stores_payment_so_find_by_id_returns_it(self, repo):
        payment = {"id": "pay_1", "customerId": "cus_1", "amount": 1000, "status": "pending"}
        repo.save_payment(payment)
        assert repo.find_payment_by_id("pay_1") == payment

    def test_find_payments_by_customer_returns_only_payments_for_given_customer(self, repo):
        repo.save_payment({"id": "pay_1", "customerId": "cus_1", "amount": 500, "status": "pending"})
        repo.save_payment({"id": "pay_2", "customerId": "cus_2", "amount": 300, "status": "pending"})
        result = repo.find_payments_by_customer("cus_1")
        assert len(result) == 1
        assert result[0]["id"] == "pay_1"

    def test_find_refunds_by_payment_returns_all_refunds_linked_to_payment(self, repo):
        repo.save_refund({"id": "ref_1", "paymentId": "pay_1", "amount": 500, "status": "succeeded"})
        repo.save_refund({"id": "ref_2", "paymentId": "pay_1", "amount": 200, "status": "succeeded"})
        result = repo.find_refunds_by_payment("pay_1")
        assert len(result) == 2

    def test_clear_empties_all_stored_data(self, repo):
        repo.save_customer({"id": "cus_1", "name": "Alice", "email": "alice@example.com"})
        repo.save_payment({"id": "pay_1", "customerId": "cus_1", "amount": 500, "status": "pending"})
        repo.clear()
        assert repo.find_customer_by_id("cus_1") is None
        assert repo.find_payment_by_id("pay_1") is None
