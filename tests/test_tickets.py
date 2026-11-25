from pytest import fixture
from fastapi.testclient import TestClient
from main import app
import pytest

client = TestClient(app)

@fixture
def test_ticket():
    return {"title": "Test Ticket", "description": "This is a test ticket"}

def test_create_ticket(test_ticket):
    response = client.post("/tickets", json=test_ticket)
    assert response.status_code == 201

    data = response.json()
    assert data["title"] == test_ticket["title"]
    assert data["description"] == test_ticket["description"]
    assert data["status"] == "new"
    assert isinstance(data["id"], int)
    assert data["id"] > 0
    assert "created_at" in data

@pytest.mark.parametrize(
    "status, other_status, expected_status, description",
    [
        ("new", "done", 200, "Получаем только новые заявки"),
        ("in_progress", "new", 200, "Получаем только заявки в работе"),
        ("done", "new", 200, "Получаем только завершенные заявки"),
    ],
)
def test_get_tickets_by_status(
    test_ticket, status, other_status, expected_status, description
):
    # Создаем первую заявку и запоминаем ее номер
    create_response = client.post("/tickets", json=test_ticket)
    assert create_response.status_code == 201
    ticket_id = create_response.json()["id"]

    # Назначаем первой заявке проверяемый статус
    update_response = client.patch(
        f"/tickets/{ticket_id}/status",
        json={"status": status}
    )
    assert update_response.status_code == 200

    # Создаем вторую заявку и запоминаем ее номер
    second_response = client.post(
        "/tickets",
        json={"title": "Вторая заявка", "description": "Для проверки фильтра"}
    )
    assert second_response.status_code == 201
    second_id = second_response.json()["id"]

    # Назначаем второй заявке другой статус
    second_update = client.patch(
        f"/tickets/{second_id}/status",
        json={"status": other_status}
    )
    assert second_update.status_code == 200

    # Запрашиваем список с фильтром
    response = client.get(f"/tickets?status={status}")
    assert response.status_code == expected_status, description
    tickets = response.json()

    # Проверяем, что вернулась только первая заявка
    assert [ticket["id"] for ticket in tickets] == [ticket_id], description
    assert tickets[0]["status"] == status, description

@pytest.mark.parametrize(
    "payload, expected_status, description",
    [
        ({"title": "", "description": "Не печатает"},
         422, "Пустой заголовок"),

        ({"title": "Принтер", "description": ""},
         422, "Пустое описание"),

        ({"title": "Принтер"},
         422, "Отсутствует обязательное описание"),

        ({"title": 123, "description": "Не печатает"},
         422, "Число вместо строкового заголовка"),
    ],
)
def test_create_ticket_invalid_data(payload, expected_status, description):
    response = client.post("/tickets", json=payload)
    assert response.status_code == expected_status, description
    list_response = client.get("/tickets")
    assert list_response.status_code == 200
    assert list_response.json() == [], description

def test_search_tickets_by_title():
    first_response = client.post("/tickets", json={"title": "Архитектура", "description": "Переписать"})
    assert first_response.status_code == 201
    first_id = first_response.json()["id"]
    second_response = client.post("/tickets", json={"title": "Замена", "description": "Переписать архитектуру"})
    assert second_response.status_code == 201
    second_id = second_response.json()["id"]
    response = client.get("/tickets", params={"search": "рхитект"})
    assert response.status_code == 200
    tickets = response.json()
    assert [ticket["id"] for ticket in tickets] == [first_id]

def test_search_tickets_with_status():
    first_response = client.post("/tickets", json={"title": "Архитектура API", "description": "Переписать"})        
    assert first_response.status_code == 201
    first_id = first_response.json()["id"]
    second_response = client.post("/tickets", json={"title": "Архитектура базы", "description": "Обновить"})
    assert second_response.status_code == 201
    second_id = second_response.json()["id"] 
    update_response = client.patch(
        f"/tickets/{first_id}/status",
        json={"status": "done"}
    )
    assert update_response.status_code == 200   
    response = client.get(
        "/tickets",
        params={"search": "Архитектура", "status": "done"}
    )
    assert response.status_code == 200
    tickets = response.json()
    assert [ticket["id"] for ticket in tickets] == [first_id]

def test_search_tickets_no_matches():
    first_response = client.post("/tickets", json={"title": "Принтер", "description": "Не печатает"})
    assert first_response.status_code == 201
    response = client.get("/tickets", params={"search": "Монитор"})
    assert response.status_code == 200
    tickets = response.json()
    assert tickets == []