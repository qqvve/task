"""Интеграционные проверки. Запуск: python -m unittest discover -s tests"""
import unittest
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app


class TaskManagerApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def create_account(self, prefix: str):
        username = f"{prefix}_{uuid4().hex[:8]}"
        response = self.client.post("/api/users/register", json={"username": username, "password": "password123"})
        self.assertEqual(response.status_code, 201)
        login = self.client.post("/api/auth/login", json={"username": username, "password": "password123"})
        self.assertEqual(login.status_code, 200)
        return login.json()["access_token"]

    def test_health_registration_conflict_and_validation(self):
        self.assertEqual(self.client.get("/api/health").json(), {"status": "ok"})
        username = f"duplicate_{uuid4().hex[:8]}"
        body = {"username": username, "password": "password123"}
        self.assertEqual(self.client.post("/api/users/register", json=body).status_code, 201)
        self.assertEqual(self.client.post("/api/users/register", json=body).status_code, 409)
        self.assertEqual(self.client.post("/api/users/register", json={"username": "BAD NAME", "password": "password123"}).status_code, 422)

    def test_cookie_bearer_task_crud_and_owner_isolation(self):
        token = self.create_account("owner")
        headers = {"Authorization": f"Bearer {token}"}
        self.assertEqual(self.client.get("/api/users/me", headers=headers).status_code, 200)
        # TestClient retains the HttpOnly Cookie, so this request uses Cookie auth only.
        self.assertEqual(self.client.get("/api/users/me").status_code, 200)
        self.assertEqual(self.client.get("/api/users/me", headers={"Authorization": "Basic invalid"}).status_code, 401)

        created = self.client.post("/api/tasks", headers=headers, json={"title": "Unit test task"})
        self.assertEqual(created.status_code, 201)
        task_id = created.json()["id"]
        self.assertEqual(created.json()["status"], "pending")
        self.assertEqual(created.json()["priority"], "medium")
        self.assertEqual(self.client.get("/api/tasks", headers=headers).json()["total"], 1)
        self.assertEqual(self.client.patch(f"/api/tasks/{task_id}", headers=headers, json={"status": "completed"}).status_code, 200)
        self.assertEqual(self.client.patch(f"/api/tasks/{task_id}", headers=headers, json={}).status_code, 422)

        other_token = self.create_account("other")
        other_headers = {"Authorization": f"Bearer {other_token}"}
        self.assertEqual(self.client.get(f"/api/tasks/{task_id}", headers=other_headers).status_code, 404)
        self.assertEqual(self.client.patch(f"/api/tasks/{task_id}", headers=other_headers, json={"title": "intrusion"}).status_code, 404)
        self.assertEqual(self.client.delete(f"/api/tasks/{task_id}", headers=other_headers).status_code, 404)

        self.assertEqual(self.client.delete(f"/api/tasks/{task_id}", headers=headers).status_code, 204)
        self.assertEqual(self.client.delete(f"/api/tasks/{task_id}", headers=headers).status_code, 404)
        self.assertEqual(self.client.post("/api/auth/logout", headers=headers).status_code, 204)
        self.assertEqual(self.client.get("/api/users/me", headers=headers).status_code, 401)


if __name__ == "__main__":
    unittest.main()
