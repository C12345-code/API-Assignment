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


class TestPostPayments:
    def test_returns_201_and_payment_with_status_pending_on_valid_input(self, client, mock_service):
        mock_service.create_payment.return_value = {
            "id": "pay_1", "customerId": "cus_1", "amount": 2999, "currency": "usd", "status": "pending"
        }
        response = client.post("/payments", json={"customerId": "cus_1", "amount": 2999, "currency": "usd"})
        assert response.status_code == 201
        assert response.json()["status"] == "pending"

    def test_returns_400_when_amount_is_missing(self, client, mock_service):
        response = client.post("/payments", json={"customerId": "cus_1", "currency": "usd"})
        assert response.status_code == 400

    def test_returns_400_when_currency_is_missing(self, client, mock_service):
        response = client.post("/payments", json={"customerId": "cus_1", "amount": 2999})
        assert response.status_code == 400

    def test_returns_400_when_customer_id_is_missing(self, client, mock_service):
        response = client.post("/payments", json={"amount": 2999, "currency": "usd"})
        assert response.status_code == 400

    def test_returns_500_with_error_message_when_service_throws_unexpectedly(self, client, mock_service):
        mock_service.create_payment.side_effect = Exception("Unexpected error")
        response = client.post("/payments", json={"customerId": "cus_1", "amount": 2999, "currency": "usd"})
        assert response.status_code == 500
        assert response.json() == {"error": "Something went wrong"}


class TestCapturePayment:
    def test_returns_200_and_updated_payment_when_capture_succeeds(self, client, mock_service):
        mock_service.capture.return_value = {
            "id": "pay_1", "status": "succeeded"
        }
        response = client.post("/payments/pay_1/capture")
        assert response.status_code == 200
        assert response.json()["status"] == "succeeded"

    def test_returns_404_when_payment_id_is_unknown(self, client, mock_service):
        mock_service.capture.side_effect = ValueError("Payment not found")
        response = client.post("/payments/unknown/capture")
        assert response.status_code == 404

    def test_returns_409_when_payment_cannot_be_captured(self, client, mock_service):
        mock_service.capture.side_effect = ValueError("Cannot capture")
        response = client.post("/payments/pay_1/capture")
        assert response.status_code == 409


class TestListPayments:
    def test_returns_200_and_list_of_all_payments(self, client, mock_service):
        mock_service.get_all_payments.return_value = []
        response = client.get("/payments")
        assert response.status_code == 200

    def test_returns_500_when_service_throws_unexpectedly(self, client, mock_service):
        mock_service.get_all_payments.side_effect = Exception("Boom")
        response = client.get("/payments")
        assert response.status_code == 500
        assert response.json() == {"error": "Something went wrong"}
