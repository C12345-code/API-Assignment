import pytest
import logging
from unittest.mock import MagicMock, patch
from app.services.payment_service import PaymentService
from app.repos.fake_payment_repo import FakePaymentRepository


@pytest.fixture
def repo():
    r = FakePaymentRepository()
    yield r
    r.clear()


@pytest.fixture
def service(repo):
    return PaymentService(repo)


@pytest.fixture
def customer(service):
    return service.create_customer("Alice", "alice@example.com")


@pytest.fixture
def pending_payment(service, customer):
    return service.create_payment(customer["id"], 2999, "usd")


@pytest.fixture
def succeeded_payment(service, pending_payment):
    return service.capture(pending_payment["id"])


class TestCreateCustomer:
    def test_returns_customer_with_correct_name_and_email(self, service):
        result = service.create_customer("Alice", "alice@example.com")
        assert result["name"] == "Alice"
        assert result["email"] == "alice@example.com"

    def test_generates_unique_id_prefixed_with_cus_(self, service):
        result = service.create_customer("Alice", "alice@example.com")
        assert result["id"].startswith("cus_")

    def test_throws_name_is_required_when_name_is_empty(self, service):
        with pytest.raises(ValueError, match="Name is required"):
            service.create_customer("", "alice@example.com")

    def test_throws_invalid_email_when_email_has_no_at(self, service):
        with pytest.raises(ValueError, match="Invalid email"):
            service.create_customer("Alice", "aliceexample.com")

    def test_throws_email_already_exists_when_email_is_registered_twice(self, service):
        service.create_customer("Alice", "alice@example.com")
        with pytest.raises(ValueError, match="Email already exists"):
            service.create_customer("Bob", "alice@example.com")


class TestCreatePayment:
    def test_returns_payment_with_status_pending(self, service, customer):
        result = service.create_payment(customer["id"], 1000, "usd")
        assert result["status"] == "pending"

    def test_generates_unique_id_prefixed_with_pay_(self, service, customer):
        result = service.create_payment(customer["id"], 1000, "usd")
        assert result["id"].startswith("pay_")

    def test_throws_customer_not_found_when_customer_id_is_unknown(self, service):
        with pytest.raises(ValueError, match="Customer not found"):
            service.create_payment("unknown_id", 1000, "usd")

    def test_throws_invalid_amount_when_amount_is_0(self, service, customer):
        with pytest.raises(ValueError, match="Invalid amount"):
            service.create_payment(customer["id"], 0, "usd")

    def test_throws_invalid_amount_when_amount_is_negative(self, service, customer):
        with pytest.raises(ValueError, match="Invalid amount"):
            service.create_payment(customer["id"], -1, "usd")

    def test_throws_invalid_amount_when_amount_is_decimal(self, service, customer):
        with pytest.raises(ValueError, match="Invalid amount"):
            service.create_payment(customer["id"], 9.99, "usd")

    def test_throws_invalid_currency_when_currency_is_not_3_characters(self, service, customer):
        with pytest.raises(ValueError, match="Invalid currency"):
            service.create_payment(customer["id"], 1000, "us")


class TestCapture:
    def test_changes_payment_status_from_pending_to_succeeded(self, service, pending_payment):
        result = service.capture(pending_payment["id"])
        assert result["status"] == "succeeded"

    def test_throws_payment_not_found_when_id_is_unknown(self, service):
        with pytest.raises(ValueError, match="Payment not found"):
            service.capture("unknown_id")

    def test_throws_cannot_capture_when_payment_status_is_already_succeeded(self, service, pending_payment):
        service.capture(pending_payment["id"])
        with pytest.raises(ValueError, match="Cannot capture"):
            service.capture(pending_payment["id"])

    def test_throws_cannot_capture_when_payment_status_is_failed(self, service, pending_payment):
        service.fail(pending_payment["id"])
        with pytest.raises(ValueError, match="Cannot capture"):
            service.capture(pending_payment["id"])


class TestFail:
    def test_changes_payment_status_from_pending_to_failed(self, service, pending_payment):
        result = service.fail(pending_payment["id"])
        assert result["status"] == "failed"

    def test_throws_payment_not_found_when_id_is_unknown(self, service):
        with pytest.raises(ValueError, match="Payment not found"):
            service.fail("unknown_id")


class TestRefundBoundary:
    def test_refund_succeeds_when_refund_amount_equals_exactly_payment_amount(self, service, succeeded_payment):
        result = service.refund(succeeded_payment["id"], succeeded_payment["amount"])
        assert result["status"] == "succeeded"

    def test_refund_throws_when_refund_is_greater_than_payment(self, service, succeeded_payment):
        with pytest.raises(ValueError, match="Refund exceeds payment amount"):
            service.refund(succeeded_payment["id"], succeeded_payment["amount"] + 1)

    def test_refund_throws_cannot_refund_when_payment_status_is_pending(self, service, pending_payment):
        with pytest.raises(ValueError, match="Cannot refund"):
            service.refund(pending_payment["id"], 100)

    def test_refund_throws_cannot_refund_when_payment_status_is_failed(self, service, pending_payment):
        service.fail(pending_payment["id"])
        with pytest.raises(ValueError, match="Cannot refund"):
            service.refund(pending_payment["id"], 100)


class TestStub:
    def test_capture_sets_status_to_succeeded_using_stub(self):
        stub_repo = MagicMock()
        stub_repo.find_payment_by_id.return_value = {
            "id": "pay_1", "amount": 1000, "status": "pending"
        }
        stub_repo.save_payment.side_effect = lambda p: p
        service = PaymentService(stub_repo)
        result = service.capture("pay_1")
        assert result["status"] == "succeeded"


class TestSpyAuditLogger:
    def test_spy_verifies_logger_warn_called_on_fail(self, service, pending_payment):
        with patch("app.services.payment_service.logger") as mock_logger:
            service.fail(pending_payment["id"])
            mock_logger.warn.assert_called_once()
            call_args = str(mock_logger.warn.call_args)
            assert pending_payment["id"] in call_args

    def test_spy_verifies_logger_warn_not_called_on_capture(self, service, pending_payment):
        with patch("app.services.payment_service.logger") as mock_logger:
            service.capture(pending_payment["id"])
            mock_logger.warn.assert_not_called()
