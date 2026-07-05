import random

import factory
from faker import Faker

from app.models import Client, Parking

fake = Faker()


class ClientFactory(factory.Factory):
    class Meta:
        model = Client

    name = factory.LazyAttribute(lambda _: fake.first_name())
    surname = factory.LazyAttribute(lambda _: fake.last_name())
    credit_card = factory.LazyAttribute(
        lambda _: fake.credit_card_number() if random.random() < 0.7 else None
    )
    car_number = factory.LazyAttribute(
        lambda _: f"{fake.random_letter().upper()}"
        f"{fake.random_letter().upper()}"
        f"{random.randint(1000, 9999)}"
    )


class ParkingFactory(factory.Factory):
    class Meta:
        model = Parking

    address = factory.LazyAttribute(lambda _: fake.street_address())
    opened = factory.LazyAttribute(lambda _: random.random() < 0.8)
    count_places = factory.LazyAttribute(lambda _: random.randint(10, 100))
    count_available_places = factory.LazyAttribute(
        lambda o: random.randint(0, o.count_places)
    )
