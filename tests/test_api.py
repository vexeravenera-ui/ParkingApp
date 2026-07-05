import pytest

from app.models import Client, ClientParking, Parking, db


class TestAPI:
    @pytest.mark.parametrize(
        "endpoint",
        [
            ("/api/clients", 200),
            ("/api/clients/1", 200),
        ],
    )
    def test_get_methods(self, client, test_data, endpoint):
        url, expected_status = endpoint
        response = client.get(url)
        assert response.status_code == expected_status

    def test_create_client(self, client, db_session):
        data = {
            "name": "Alice",
            "surname": "Smith",
            "credit_card": "5555555555554444",
            "car_number": "AL1234",
        }
        response = client.post("/api/clients", json=data)
        assert response.status_code == 201
        response_data = response.get_json()
        assert response_data["name"] == data["name"]
        assert response_data["surname"] == data["surname"]
        client_record = Client.query.filter_by(name="Alice").first()
        assert client_record is not None
        assert client_record.car_number == "AL1234"

    def test_create_parking(self, client, db_session):
        data = {
            "address": "New Parking 123",
            "opened": True,
            "count_places": 50,
            "count_available_places": 30,
        }
        response = client.post("/api/parkings", json=data)
        assert response.status_code == 201
        response_data = response.get_json()
        assert response_data["address"] == data["address"]
        assert response_data["count_places"] == data["count_places"]
        parking_record = Parking.query.filter_by(address="New Parking 123").first()
        assert parking_record is not None
        assert parking_record.count_available_places == 30

    @pytest.mark.parking
    def test_enter_parking(self, client, test_data, db_session):
        parking_data = test_data["parking"]
        new_client = Client(
            name="Parking",
            surname="User",
            credit_card="1234567890123456",
            car_number="PK1234",
        )
        db_session.add(new_client)
        db_session.commit()
        initial_available = parking_data.count_available_places
        data = {
            "client_id": new_client.id,
            "parking_id": parking_data.id,
        }
        response = client.post("/api/client_parkings", json=data)
        assert response.status_code == 201
        response_data = response.get_json()
        assert response_data["client_id"] == new_client.id
        assert response_data["parking_id"] == parking_data.id
        parking_updated = db.session.get(Parking, parking_data.id)
        assert parking_updated.count_available_places == initial_available - 1
        cp_record = ClientParking.query.filter_by(
            client_id=new_client.id,
            parking_id=parking_data.id,
            time_out=None,
        ).first()
        assert cp_record is not None

    @pytest.mark.parking
    def test_exit_parking(self, client, test_data, db_session):
        client_data = test_data["client"]
        parking_data = test_data["parking"]
        initial_available = parking_data.count_available_places
        data = {
            "client_id": client_data.id,
            "parking_id": parking_data.id,
        }
        response = client.delete("/api/client_parkings", json=data)
        assert response.status_code == 200
        response_data = response.get_json()
        assert response_data["client_id"] == client_data.id
        parking_updated = db.session.get(Parking, parking_data.id)
        assert parking_updated.count_available_places == initial_available + 1
        cp_record = ClientParking.query.filter_by(
            client_id=client_data.id,
            parking_id=parking_data.id,
        ).first()
        assert cp_record.time_out is not None
        assert cp_record.time_out >= cp_record.time_in

    def test_enter_closed_parking(self, client, test_data, db_session):
        closed_parking = Parking(
            address="Closed Parking",
            opened=False,
            count_places=10,
            count_available_places=5,
        )
        db_session.add(closed_parking)
        db_session.commit()
        client_data = Client(
            name="Closed",
            surname="User",
            credit_card="1234567890123456",
            car_number="CL1234",
        )
        db_session.add(client_data)
        db_session.commit()
        data = {
            "client_id": client_data.id,
            "parking_id": closed_parking.id,
        }
        response = client.post("/api/client_parkings", json=data)
        assert response.status_code == 400
        assert "Parking is closed" in response.get_json()["error"]

    def test_exit_without_card(self, client, test_data, db_session):
        no_card_client = Client(
            name="NoCard",
            surname="User",
            credit_card=None,
            car_number="NC1234",
        )
        db_session.add(no_card_client)
        db_session.commit()
        parking_data = test_data["parking"]
        enter_data = {
            "client_id": no_card_client.id,
            "parking_id": parking_data.id,
        }
        client.post("/api/client_parkings", json=enter_data)
        exit_data = {
            "client_id": no_card_client.id,
            "parking_id": parking_data.id,
        }
        response = client.delete("/api/client_parkings", json=exit_data)
        assert response.status_code == 400
        assert "No credit card attached" in response.get_json()["error"]

    def test_enter_no_available_places(self, client, test_data, db_session):
        full_parking = Parking(
            address="Full Parking",
            opened=True,
            count_places=5,
            count_available_places=0,
        )
        db_session.add(full_parking)
        db_session.commit()
        client_data = Client(
            name="Full",
            surname="User",
            credit_card="1234567890123456",
            car_number="FL1234",
        )
        db_session.add(client_data)
        db_session.commit()
        data = {
            "client_id": client_data.id,
            "parking_id": full_parking.id,
        }
        response = client.post("/api/client_parkings", json=data)
        assert response.status_code == 400
        assert "No available places" in response.get_json()["error"]
