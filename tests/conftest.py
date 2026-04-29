import pytest
from paint_calculator.run import app as flask_app


@pytest.fixture(scope="session")
def app():
    flask_app.config.update({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
    })
    yield flask_app


@pytest.fixture(scope="session")
def client(app):
    return app.test_client()
