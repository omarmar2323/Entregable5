import json

import pytest


class Test_index_route:
    """Pruebas para la ruta raiz."""

    def test_index_get(self, client):
        response = client.get("/")
        assert response.status_code == 200
        assert b"Bienvenido" in response.data or b"bienvenido" in response.data.lower()

    def test_index_contains_form(self, client):
        response = client.get("/")
        assert b"<form" in response.data
        assert b"usuario" in response.data


class Test_start_route:
    """Pruebas para la ruta /start."""

    def test_start_post_with_name(self, client):
        response = client.post("/start", data={"usuario": "testuser"}, follow_redirects=False)
        assert response.status_code == 302
        assert "/solver/testuser" in response.location

    def test_start_post_empty_name_uses_anonimo(self, client):
        response = client.post("/start", data={"usuario": ""}, follow_redirects=False)
        assert response.status_code == 302
        assert "/solver/anonimo" in response.location

    def test_start_post_no_data_uses_anonimo(self, client):
        response = client.post("/start", data={}, follow_redirects=False)
        assert response.status_code == 302
        assert "/solver/anonimo" in response.location


class Test_solver_route:
    """Pruebas para la ruta /solver/{nombre}."""

    def test_solver_get_creates_user(self, client):
        response = client.get("/solver/newuser")
        assert response.status_code == 200
        assert b"newuser" in response.data

    def test_solver_get_existing_user(self, client):
        client.post("/start", data={"usuario": "existing"})
        response = client.get("/solver/existing")
        assert response.status_code == 200
        assert b"existing" in response.data

    def test_solver_contains_form(self, client):
        response = client.get("/solver/testuser")
        assert b"<form" in response.data
        assert b"equation" in response.data


class Test_find_route:
    """Pruebas para la ruta /find."""

    def test_find_linear_equation(self, client):
        client.get("/solver/testuser")
        response = client.post(
            "/find",
            data=json.dumps({"equation": "x + 1 = 0", "usuario": "testuser"}),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["x1"] == "-1"
        assert data["description"] == "solucion unica"

    def test_find_quadratic_equation(self, client):
        client.get("/solver/testuser")
        response = client.post(
            "/find",
            data=json.dumps({"equation": "x^2 - 4 = 0", "usuario": "testuser"}),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["x1"] is not None
        assert data["x2"] is not None
        assert "reales" in data["description"]

    def test_find_complex_roots(self, client):
        client.get("/solver/testuser")
        response = client.post(
            "/find",
            data=json.dumps({"equation": "x^2 + 1 = 0", "usuario": "testuser"}),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "imaginarias" in data["description"]

    def test_find_empty_equation(self, client):
        client.get("/solver/testuser")
        response = client.post(
            "/find",
            data=json.dumps({"equation": "", "usuario": "testuser"}),
            content_type="application/json",
        )
        assert response.status_code == 400
        data = response.get_json()
        assert "inconsistente" in data["message"]

    def test_find_out_of_scope(self, client):
        client.get("/solver/testuser")
        response = client.post(
            "/find",
            data=json.dumps({"equation": "x^3 + 1 = 0", "usuario": "testuser"}),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["description"] == "ecuacion fuera de alcance"

    def test_find_returns_from_database_on_repeat(self, client):
        client.get("/solver/testuser")
        client.post(
            "/find",
            data=json.dumps({"equation": "x + 2 = 0", "usuario": "testuser"}),
            content_type="application/json",
        )
        response = client.post(
            "/find",
            data=json.dumps({"equation": "x + 2 = 0", "usuario": "testuser"}),
            content_type="application/json",
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["source"] == "database"


class Test_health_route:
    """Pruebas para la ruta /health."""

    def test_health_returns_ok(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.get_json()
        assert data["message"] == "base de datos ok"
