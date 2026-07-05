import sys
from datetime import datetime, timedelta
from pathlib import Path

# Добавляем корневую папку в PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest

from app import create_app
from app.config import TestingConfig
from app.models import Client, ClientParking, Parking, db


@pytest.fixture(scope="session")
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def db_session(app):
    with app.app_context():
        yield db.session


@pytest.fixture
def test_data(db_session):
    client = Client(
        name="Test",
        surname="User",
        credit_card="1234567890123456",
        car_number="AB1234",
    )
    parking = Parking(
        address="Test Street 1",
        opened=True,
        count_places=10,
        count_available_places=5,
    )
    db_session.add(client)
    db_session.add(parking)
    db_session.commit()

    client_parking = ClientParking(
        client_id=client.id,
        parking_id=parking.id,
        time_in=datetime.utcnow() - timedelta(hours=2),
        time_out=None,
    )
    db_session.add(client_parking)
    db_session.commit()

    return {
        "client": client,
        "parking": parking,
        "client_parking": client_parking,
    }


@pytest.fixture
def test_client(db_session):
    client = Client(
        name="John",
        surname="Doe",
        credit_card="4111111111111111",
        car_number="XYZ789",
    )
    db_session.add(client)
    db_session.commit()
    return client


@pytest.fixture
def test_parking(db_session):
    parking = Parking(
        address="Parking Street 42",
        opened=True,
        count_places=20,
        count_available_places=15,
    )
    db_session.add(parking)
    db_session.commit()
    return parking
