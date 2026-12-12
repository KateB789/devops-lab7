import pytest
from fastapi.testclient import TestClient

from user_backend.__main__ import app
from user_backend.db.session import engine
from user_backend.models.base import Base

# Создаём таблицы, если их ещё нет в используемой БД
Base.metadata.create_all(bind=engine)

client = TestClient(app)


def create_test_user():
    """Создание тестового пользователя"""
    user_data = {
        "name": "Test User",
        "age": 20,
        "male": True
    }

    response = client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201

    return response.json()


def delete_test_user(user_id):
    """Удаление тестового пользователя"""
    response = client.delete(
        "/api/v1/users",
        params={"user_id": user_id}
    )
    assert response.status_code == 204


def test_get_existing_user():
    """Получение существующего пользователя"""
    user_id = create_test_user()

    try:
        response = client.get(f"/api/v1/users/{user_id}")

        assert response.status_code == 200
        assert response.json() == {
            "id": user_id,
            "name": "Test User",
            "age": 20,
            "male": True
        }
    finally:
        delete_test_user(user_id)


def test_get_nonexistent_user():
    """Получение несуществующего пользователя"""
    response = client.get("/api/v1/users/2147483647")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_get_users():
    """Получение списка пользователей"""
    user_id = create_test_user()

    try:
        response = client.get("/api/v1/users/")

        assert response.status_code == 200
        assert isinstance(response.json(), list)
        assert any(user["id"] == user_id for user in response.json())
    finally:
        delete_test_user(user_id)


def test_create_user():
    """Создание нового пользователя"""
    user_id = create_test_user()

    try:
        assert isinstance(user_id, int)

        response = client.get(f"/api/v1/users/{user_id}")

        assert response.status_code == 200
        assert response.json()["name"] == "Test User"
    finally:
        delete_test_user(user_id)


def test_update_user():
    """Изменение данных пользователя"""
    user_id = create_test_user()

    try:
        updated_data = {
            "name": "Updated User",
            "age": 25
        }

        response = client.put(
            f"/api/v1/users/{user_id}",
            json=updated_data
        )

        assert response.status_code == 204

        get_response = client.get(f"/api/v1/users/{user_id}")

        assert get_response.status_code == 200
        assert get_response.json()["name"] == "Updated User"
        assert get_response.json()["age"] == 25
        assert get_response.json()["male"] is True
    finally:
        delete_test_user(user_id)


def test_delete_user():
    """Удаление пользователя"""
    user_id = create_test_user()

    response = client.delete(
        "/api/v1/users",
        params={"user_id": user_id}
    )

    assert response.status_code == 204

    get_response = client.get(f"/api/v1/users/{user_id}")

    assert get_response.status_code == 404

