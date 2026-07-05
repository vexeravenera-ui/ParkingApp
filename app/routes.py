from datetime import datetime
from typing import Tuple

from flask import Blueprint, jsonify, request
from flask.wrappers import Response

from app.models import Client, ClientParking, Parking, db

api_bp = Blueprint("api", __name__)


@api_bp.route("/clients", methods=["GET"])
def get_clients() -> Tuple[Response, int]:
    clients = Client.query.all()
    return jsonify([client.to_dict() for client in clients]), 200


@api_bp.route("/clients/<int:client_id>", methods=["GET"])
def get_client(client_id: int) -> Tuple[Response, int]:
    client = db.session.get(Client, client_id)
    if not client:
        return jsonify({"error": "Client not found"}), 404
    return jsonify(client.to_dict()), 200


@api_bp.route("/clients", methods=["POST"])
def create_client() -> Tuple[Response, int]:
    data = request.get_json()
    if not data.get("name") or not data.get("surname"):
        return jsonify({"error": "Name and surname are required"}), 400

    client = Client(
        name=data["name"],
        surname=data["surname"],
        credit_card=data.get("credit_card"),
        car_number=data.get("car_number"),
    )
    db.session.add(client)
    db.session.commit()
    return jsonify(client.to_dict()), 201


@api_bp.route("/parkings", methods=["POST"])
def create_parking() -> Tuple[Response, int]:
    data = request.get_json()
    if not data.get("address") or not data.get("count_places"):
        return jsonify({"error": "Address and count_places are required"}), 400

    parking = Parking(
        address=data["address"],
        opened=data.get("opened", True),
        count_places=data["count_places"],
        count_available_places=data.get("count_available_places", data["count_places"]),
    )
    db.session.add(parking)
    db.session.commit()
    return jsonify(parking.to_dict()), 201


@api_bp.route("/client_parkings", methods=["POST"])
def enter_parking() -> Tuple[Response, int]:
    data = request.get_json()
    if not data.get("client_id") or not data.get("parking_id"):
        return jsonify({"error": "client_id and parking_id are required"}), 400

    client = db.session.get(Client, data["client_id"])
    if not client:
        return jsonify({"error": "Client not found"}), 404

    parking = db.session.get(Parking, data["parking_id"])
    if not parking:
        return jsonify({"error": "Parking not found"}), 404

    if not parking.opened:
        return jsonify({"error": "Parking is closed"}), 400

    if parking.count_available_places <= 0:
        return jsonify({"error": "No available places"}), 400

    existing = ClientParking.query.filter_by(
        client_id=client.id,
        parking_id=parking.id,
        time_out=None,
    ).first()

    if existing:
        return jsonify({"error": "Client already parked here"}), 400

    parking.count_available_places -= 1

    client_parking = ClientParking(
        client_id=client.id,
        parking_id=parking.id,
        time_in=datetime.utcnow(),
    )

    db.session.add(client_parking)
    db.session.commit()
    return jsonify(client_parking.to_dict()), 201


@api_bp.route("/client_parkings", methods=["DELETE"])
def exit_parking() -> Tuple[Response, int]:
    data = request.get_json()
    if not data.get("client_id") or not data.get("parking_id"):
        return jsonify({"error": "client_id and parking_id are required"}), 400

    client = db.session.get(Client, data["client_id"])
    if not client:
        return jsonify({"error": "Client not found"}), 404

    parking = db.session.get(Parking, data["parking_id"])
    if not parking:
        return jsonify({"error": "Parking not found"}), 404

    client_parking = ClientParking.query.filter_by(
        client_id=client.id,
        parking_id=parking.id,
        time_out=None,
    ).first()

    if not client_parking:
        return jsonify({"error": "Client is not parked here"}), 400

    if not client.credit_card:
        return jsonify({"error": "No credit card attached"}), 400

    parking.count_available_places += 1
    client_parking.time_out = datetime.utcnow()

    if client_parking.time_out < client_parking.time_in:
        return jsonify({"error": "Time out cannot be less than time in"}), 400

    db.session.commit()
    return jsonify(client_parking.to_dict()), 200
