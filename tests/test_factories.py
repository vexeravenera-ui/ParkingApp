from app.models import Client, Parking
from tests.factories import ClientFactory, ParkingFactory


class TestFactories:
    def test_client_factory(self, db_session):
        initial_count = Client.query.count()
        client = ClientFactory()
        db_session.add(client)
        db_session.commit()
        assert client.id is not None
        assert client.name is not None
        assert client.surname is not None
        assert client.car_number is not None
        new_count = Client.query.count()
        assert new_count == initial_count + 1
        assert client.credit_card is None or len(client.credit_card) > 0

    def test_parking_factory(self, db_session):
        initial_count = Parking.query.count()
        parking = ParkingFactory()
        db_session.add(parking)
        db_session.commit()
        assert parking.id is not None
        assert parking.address is not None
        assert parking.count_places > 0
        assert parking.count_available_places >= 0
        assert parking.count_available_places <= parking.count_places
        new_count = Parking.query.count()
        assert new_count == initial_count + 1

    def test_multiple_clients_factory(self, db_session):
        initial_count = Client.query.count()
        clients = [ClientFactory() for _ in range(5)]
        for client in clients:
            db_session.add(client)
        db_session.commit()
        new_count = Client.query.count()
        assert new_count == initial_count + 5
        for client in clients:
            assert client.id is not None
            assert client.name is not None
            assert client.surname is not None

    def test_parking_factory_with_specific_values(self, db_session):
        parking = ParkingFactory(
            address="Specific Address",
            count_places=100,
            count_available_places=50,
        )
        db_session.add(parking)
        db_session.commit()
        assert parking.address == "Specific Address"
        assert parking.count_places == 100
        assert parking.count_available_places == 50
        assert parking.opened in [True, False]
        assert parking.id is not None
