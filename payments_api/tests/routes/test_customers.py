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


class TestPostCustomers:
    def test_returns_201_and_new_customer_object_on_valid_input(self, client, mock_service):
        mock_service.create_customer.return_value = {
            "id": "cus_1", "name": "Alice", "email": "alice@example.com"
        }
        response = client.post("/customers", json={"name": "Alice", "email": "alice@example.com"})
        assert response.status_code == 201
        assert response.json()["name"] == "Alice"

    def test_returns_400_when_name_is_missing_from_the_body(self, client, mock_service):
        response = client.post("/customers", json={"email": "alice@example.com"})
        assert response.status_code == 400

    def test_returns_400_when_email_is_missing_from_the_body(self, client, mock_service):
        response = client.post("/customers", json={"name": "Alice"})
        assert response.status_code == 400

    def test_service_create_customer_is_not_called_when_input_is_invalid(self, client, mock_service):
        client.post("/customers", json={"name": "Alice"})
        mock_service.create_customer.assert_not_called()


class TestGetCustomer:
    def test_returns_200_and_customer_when_found(self, client, mock_service):
        mock_service.get_customer.return_value = {
            "id": "cus_1", "name": "Alice", "email": "alice@example.com"
        }
        response = client.get("/customers/cus_1")
        assert response.status_code == 200

    def test_returns_404_when_customer_not_found(self, client, mock_service):
        mock_service.get_customer.side_effect = ValueError("Customer not found")
        response = client.get("/customers/unknown")
        assert response.status_code == 404
        assert "Customer not found" in response.json()["error"]
