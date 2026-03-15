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


class TestPostRefunds:
    def test_returns_201_and_refund_object_on_valid_input(self, client, mock_service):
        mock_service.refund.return_value = {
            "id": "ref_1", "paymentId": "pay_1", "amount": 1000, "status": "succeeded"
        }
        response = client.post("/refunds", json={"paymentId": "pay_1", "amount": 1000})
        assert response.status_code == 201
        assert response.json()["status"] == "succeeded"

    def test_returns_400_when_payment_id_is_missing(self, client, mock_service):
        response = client.post("/refunds", json={"amount": 1000})
        assert response.status_code == 400

    def test_returns_400_when_amount_is_missing(self, client, mock_service):
        response = client.post("/refunds", json={"paymentId": "pay_1"})
        assert response.status_code == 400

    def test_returns_422_when_refund_amount_exceeds_payment_amount(self, client, mock_service):
        mock_service.refund.side_effect = ValueError("Refund exceeds payment amount")
        response = client.post("/refunds", json={"paymentId": "pay_1", "amount": 99999})
        assert response.status_code == 422


class TestGetRefund:
    def test_returns_200_and_refund_when_found(self, client, mock_service):
        mock_service.get_refund.return_value = {
            "id": "ref_1", "paymentId": "pay_1", "amount": 500, "status": "succeeded"
        }
        response = client.get("/refunds/ref_1")
        assert response.status_code == 200

    def test_returns_404_when_refund_not_found(self, client, mock_service):
        mock_service.get_refund.side_effect = ValueError("Refund not found")
        response = client.get("/refunds/unknown")
        assert response.status_code == 404
        assert "Refund not found" in response.json()["error"]
