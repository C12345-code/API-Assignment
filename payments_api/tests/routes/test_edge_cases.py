import pytest
from unittest.mock import MagicMock
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def mock_service():
    return MagicMock()


@pytest.fixture
def client(mock_service):
    app.state.service = mock_service
    return TestClient(app)


class TestPaymentAmountBoundaries:
    def test_post_payments_amount_of_1_minimum_returns_201(self, client, mock_service):
        mock_service.create_payment.return_value = {
            "id": "pay_1", "customerId": "cus_1", "amount": 1, "currency": "usd", "status": "pending"
        }
        response = client.post("/payments", json={"customerId": "cus_1", "amount": 1, "currency": "usd"})
        assert response.status_code == 201

    def test_post_payments_amount_of_0_returns_400(self, client, mock_service):
        mock_service.create_payment.side_effect = ValueError("Invalid amount")
        response = client.post("/payments", json={"customerId": "cus_1", "amount": 0, "currency": "usd"})
        assert response.status_code == 400

    def test_post_payments_amount_of_negative_1_returns_400(self, client, mock_service):
        mock_service.create_payment.side_effect = ValueError("Invalid amount")
        response = client.post("/payments", json={"customerId": "cus_1", "amount": -1, "currency": "usd"})
        assert response.status_code == 400

    def test_post_payments_decimal_amount_returns_400(self, client, mock_service):
        mock_service.create_payment.side_effect = ValueError("Invalid amount")
        response = client.post("/payments", json={"customerId": "cus_1", "amount": 9.99, "currency": "usd"})
        assert response.status_code == 400

    def test_post_refunds_full_refund_equal_to_payment_amount_returns_201(self, client, mock_service):
        mock_service.refund.return_value = {
            "id": "ref_1", "paymentId": "pay_1", "amount": 2999, "status": "succeeded"
        }
        response = client.post("/refunds", json={"paymentId": "pay_1", "amount": 2999})
        assert response.status_code == 201

    def test_post_refunds_one_penny_over_payment_amount_returns_422(self, client, mock_service):
        mock_service.refund.side_effect = ValueError("Refund exceeds payment amount")
        response = client.post("/refunds", json={"paymentId": "pay_1", "amount": 3000})
        assert response.status_code == 422


class TestCustomerNameLengthBoundaries:
    def test_post_customers_name_of_1_character_returns_201(self, client, mock_service):
        mock_service.create_customer.return_value = {
            "id": "cus_1", "name": "A", "email": "a@example.com"
        }
        response = client.post("/customers", json={"name": "A", "email": "a@example.com"})
        assert response.status_code == 201

    def test_post_customers_name_of_100_characters_returns_201(self, client, mock_service):
        name = "A" * 100
        mock_service.create_customer.return_value = {
            "id": "cus_1", "name": name, "email": "a@example.com"
        }
        response = client.post("/customers", json={"name": name, "email": "a@example.com"})
        assert response.status_code == 201

    def test_post_customers_name_of_101_characters_returns_400(self, client, mock_service):
        mock_service.create_customer.side_effect = ValueError("Name too long")
        name = "A" * 101
        response = client.post("/customers", json={"name": name, "email": "a@example.com"})
        assert response.status_code == 400


class TestNotFoundEndpoints:
    def test_get_customers_unknown_id_returns_404_with_error(self, client, mock_service):
        mock_service.get_customer.side_effect = ValueError("Customer not found")
        response = client.get("/customers/unknown")
        assert response.status_code == 404
        assert response.json()["error"] == "Customer not found"

    def test_get_customers_id_payments_unknown_customer_returns_404(self, client, mock_service):
        mock_service.get_payments_for_customer.side_effect = ValueError("Customer not found")
        response = client.get("/customers/unknown/payments")
        assert response.status_code == 404
        assert "Customer not found" in response.json()["error"]

    def test_get_payments_unknown_id_returns_404_with_error(self, client, mock_service):
        mock_service.get_payment.side_effect = ValueError("Payment not found")
        response = client.get("/payments/unknown")
        assert response.status_code == 404
        assert response.json()["error"] == "Payment not found"

    def test_post_payments_capture_unknown_id_returns_404(self, client, mock_service):
        mock_service.capture.side_effect = ValueError("Payment not found")
        response = client.post("/payments/unknown/capture")
        assert response.status_code == 404
        assert "Payment not found" in response.json()["error"]

    def test_post_payments_fail_unknown_id_returns_404(self, client, mock_service):
        mock_service.fail.side_effect = ValueError("Payment not found")
        response = client.post("/payments/unknown/fail")
        assert response.status_code == 404
        assert "Payment not found" in response.json()["error"]

    def test_get_refunds_unknown_id_returns_404_with_error(self, client, mock_service):
        mock_service.get_refund.side_effect = ValueError("Refund not found")
        response = client.get("/refunds/unknown")
        assert response.status_code == 404
        assert response.json()["error"] == "Refund not found"


class TestInputVariations:
    def test_post_payments_no_body_at_all_returns_400(self, client, mock_service):
        response = client.post("/payments", content=b"", headers={"Content-Type": "application/json"})
        assert response.status_code == 400

    def test_post_payments_amount_null_returns_400(self, client, mock_service):
        response = client.post("/payments", json={"customerId": "cus_1", "amount": None, "currency": "usd"})
        assert response.status_code == 400

    def test_post_payments_amount_0_returns_400(self, client, mock_service):
        mock_service.create_payment.side_effect = ValueError("Invalid amount")
        response = client.post("/payments", json={"customerId": "cus_1", "amount": 0, "currency": "usd"})
        assert response.status_code == 400

    def test_post_payments_currency_empty_string_returns_400(self, client, mock_service):
        response = client.post("/payments", json={"customerId": "cus_1", "amount": 1000, "currency": ""})
        assert response.status_code == 400

    def test_post_customers_email_with_no_at_returns_400(self, client, mock_service):
        mock_service.create_customer.side_effect = ValueError("Invalid email")
        response = client.post("/customers", json={"name": "Alice", "email": "aliceexample.com"})
        assert response.status_code == 400

    def test_post_customers_same_email_twice_returns_409(self, client, mock_service):
        mock_service.create_customer.side_effect = ValueError("Email already exists")
        response = client.post("/customers", json={"name": "Bob", "email": "alice@example.com"})
        assert response.status_code == 409


class TestUnexpectedFailures:
    def test_get_payments_service_throws_returns_500_generic_message(self, client, mock_service):
        mock_service.get_all_payments.side_effect = Exception("DB connection lost")
        response = client.get("/payments")
        assert response.status_code == 500
        assert response.json() == {"error": "Something went wrong"}

    def test_post_payments_service_throws_after_validation_passes_returns_500(self, client, mock_service):
        mock_service.create_payment.side_effect = Exception("Unexpected DB error")
        response = client.post("/payments", json={"customerId": "cus_1", "amount": 1000, "currency": "usd"})
        assert response.status_code == 500
        assert response.json() == {"error": "Something went wrong"}

    def test_post_refunds_service_throws_returns_500_generic_message(self, client, mock_service):
        mock_service.refund.side_effect = Exception("Unexpected error")
        response = client.post("/refunds", json={"paymentId": "pay_1", "amount": 100})
        assert response.status_code == 500
        assert response.json() == {"error": "Something went wrong"}
