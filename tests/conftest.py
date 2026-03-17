import pytest

from app import create_app
from app.extensions import db


@pytest.fixture
def app():
    """Crea una instancia de la aplicacion para testing."""
    test_config = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "SWAGGER": {"title": "Test API", "uiversion": 3},
    }
    app = create_app(test_config)

    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """Cliente de prueba para realizar requests."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Runner de CLI para pruebas de comandos."""
    return app.test_cli_runner()
