import hashlib
from datetime import datetime, timedelta

TRIP_LENGTH_MINUTES = 60

DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M"


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class User:
    role = "User"

    def __init__(self, user_id, name, email, phone, password_hash):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.phone = phone
        self.password_hash = password_hash

    def check_password(self, password):
        return hash_password(password) == self.password_hash

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "password_hash": self.password_hash,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(**data)


class Customer(User):
    role = "Customer"

    def __init__(self, user_id, name, email, phone, password_hash, address):
        super().__init__(user_id, name, email, phone, password_hash)
        self.address = address

    def to_dict(self):
        data = super().to_dict()
        data["address"] = self.address
        return data


class Driver(User):
    role = "Driver"

    def __init__(self, user_id, name, email, phone, password_hash, car_model, car_reg):
        super().__init__(user_id, name, email, phone, password_hash)
        self.car_model = car_model
        self.car_reg = car_reg

    def to_dict(self):
        data = super().to_dict()
        data["car_model"] = self.car_model
        data["car_reg"] = self.car_reg
        return data


class Admin(User):
    role = "Admin"


class Booking:
    PENDING = "Pending"
    ASSIGNED = "Assigned"
    CANCELLED = "Cancelled"

    def __init__(self, booking_id, customer_id, pickup, dropoff, date, time,
                 status=PENDING, driver_id=None):
        self.booking_id = booking_id
        self.customer_id = customer_id
        self.pickup = pickup
        self.dropoff = dropoff
        self.date = date
        self.time = time
        self.status = status
        self.driver_id = driver_id

    def start(self):
        return datetime.strptime(self.date + " " + self.time, DATE_FORMAT + " " + TIME_FORMAT)

    def end(self):
        return self.start() + timedelta(minutes=TRIP_LENGTH_MINUTES)

    def overlaps(self, other):
        return self.start() < other.end() and other.start() < self.end()

    def is_active(self):
        return self.status != Booking.CANCELLED

    def is_upcoming(self):
        return self.is_active() and self.start() > datetime.now()

    def to_dict(self):
        return {
            "booking_id": self.booking_id,
            "customer_id": self.customer_id,
            "pickup": self.pickup,
            "dropoff": self.dropoff,
            "date": self.date,
            "time": self.time,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(**data)
