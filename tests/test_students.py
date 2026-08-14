"""
Test suite for the Student Management API.

Covers, per endpoint: the happy path, not-found handling, and
validation/conflict errors — matching what a real reviewer will
check (status codes, validation, error handling).
"""


def _create(client, payload):
    return client.post("/students", json=payload)


class TestHealthCheck:
    def test_root_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()


class TestListStudents:
    def test_returns_empty_list_when_no_students(self, client):
        response = client.get("/students")
        assert response.status_code == 200
        assert response.json() == []

    def test_returns_all_created_students(self, client, sample_student_payload):
        _create(client, sample_student_payload)
        _create(client, {**sample_student_payload, "email": "grace@example.com", "name": "Grace Hopper"})

        response = client.get("/students")

        assert response.status_code == 200
        assert len(response.json()) == 2


class TestCreateStudent:
    def test_creates_student_and_returns_201(self, client, sample_student_payload):
        response = _create(client, sample_student_payload)

        assert response.status_code == 201
        body = response.json()
        assert body["id"] == 1
        assert body["name"] == sample_student_payload["name"]
        assert body["email"] == sample_student_payload["email"]
        assert "created_at" in body
        assert "updated_at" in body

    def test_duplicate_email_returns_409(self, client, sample_student_payload):
        _create(client, sample_student_payload)

        response = _create(client, {**sample_student_payload, "name": "Someone Else"})

        assert response.status_code == 409
        assert "detail" in response.json()

    def test_invalid_email_returns_422(self, client, sample_student_payload):
        response = _create(client, {**sample_student_payload, "email": "not-an-email"})
        assert response.status_code == 422

    def test_negative_age_returns_422(self, client, sample_student_payload):
        response = _create(client, {**sample_student_payload, "age": -5})
        assert response.status_code == 422

    def test_missing_required_field_returns_422(self, client, sample_student_payload):
        payload = sample_student_payload.copy()
        del payload["name"]
        response = _create(client, payload)
        assert response.status_code == 422

    def test_empty_name_returns_422(self, client, sample_student_payload):
        response = _create(client, {**sample_student_payload, "name": ""})
        assert response.status_code == 422


class TestGetStudent:
    def test_returns_existing_student(self, client, sample_student_payload):
        created = _create(client, sample_student_payload).json()

        response = client.get(f"/students/{created['id']}")

        assert response.status_code == 200
        assert response.json()["email"] == sample_student_payload["email"]

    def test_missing_student_returns_404(self, client):
        response = client.get("/students/999")
        assert response.status_code == 404
        assert "detail" in response.json()


class TestUpdateStudent:
    def test_updates_existing_student(self, client, sample_student_payload):
        created = _create(client, sample_student_payload).json()

        response = client.put(
            f"/students/{created['id']}",
            json={**sample_student_payload, "name": "Ada L.", "age": 22},
        )

        assert response.status_code == 200
        body = response.json()
        assert body["name"] == "Ada L."
        assert body["age"] == 22
        assert body["id"] == created["id"]

    def test_preserves_created_at_on_update(self, client, sample_student_payload):
        created = _create(client, sample_student_payload).json()

        response = client.put(f"/students/{created['id']}", json=sample_student_payload)

        assert response.json()["created_at"] == created["created_at"]

    def test_missing_student_returns_404(self, client, sample_student_payload):
        response = client.put("/students/999", json=sample_student_payload)
        assert response.status_code == 404

    def test_update_to_another_students_email_returns_409(self, client, sample_student_payload):
        first = _create(client, sample_student_payload).json()
        _create(client, {**sample_student_payload, "email": "grace@example.com", "name": "Grace Hopper"})

        response = client.put(
            f"/students/{first['id']}",
            json={**sample_student_payload, "email": "grace@example.com"},
        )

        assert response.status_code == 409

    def test_update_with_same_own_email_succeeds(self, client, sample_student_payload):
        created = _create(client, sample_student_payload).json()

        response = client.put(f"/students/{created['id']}", json={**sample_student_payload, "age": 25})

        assert response.status_code == 200

    def test_invalid_payload_returns_422(self, client, sample_student_payload):
        created = _create(client, sample_student_payload).json()

        response = client.put(f"/students/{created['id']}", json={**sample_student_payload, "age": 0})

        assert response.status_code == 422


class TestDeleteStudent:
    def test_deletes_existing_student(self, client, sample_student_payload):
        created = _create(client, sample_student_payload).json()

        response = client.delete(f"/students/{created['id']}")

        assert response.status_code == 204
        assert response.content == b""

        follow_up = client.get(f"/students/{created['id']}")
        assert follow_up.status_code == 404

    def test_missing_student_returns_404(self, client):
        response = client.delete("/students/999")
        assert response.status_code == 404
