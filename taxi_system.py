import os
import re
from datetime import datetime, timedelta

from models import (Admin, Booking, Customer, Driver, DATE_FORMAT, TIME_FORMAT,
                    hash_password)
from storage import Storage

DEFAULT_DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class TaxiSystem:
    def __init__(self, data_folder=DEFAULT_DATA_FOLDER, add_demo_data=True):
        self.storage = Storage(data_folder)
        self.customers = {}
        self.drivers = {}
        self.admins = {}
        self.bookings = {}

        first_run = not self.storage.exists("customers.json")
        self.load()
        if first_run and add_demo_data:
            self.add_demo_data()

    def load(self):
        for item in self.storage.load("customers.json", []):
            customer = Customer.from_dict(item)
            self.customers[customer.user_id] = customer

        for item in self.storage.load("drivers.json", []):
            driver = Driver.from_dict(item)
            self.drivers[driver.user_id] = driver

        for item in self.storage.load("admins.json", []):
            admin = Admin.from_dict(item)
            self.admins[admin.user_id] = admin

        for item in self.storage.load("bookings.json", []):
            booking = Booking.from_dict(item)
            self.bookings[booking.booking_id] = booking

        assignments = self.storage.load("assignments.json", {})
        for booking_id, driver_id in assignments.items():
            if booking_id in self.bookings:
                self.bookings[booking_id].driver_id = driver_id

        if not self.admins:
            self.admins["A001"] = Admin("A001", "Admin", "admin@taxi.com",
                                        "07000000000", hash_password("admin123"))
            self.save()

    def save(self):
        self.storage.save("customers.json", [c.to_dict() for c in self.customers.values()])
        self.storage.save("drivers.json", [d.to_dict() for d in self.drivers.values()])
        self.storage.save("admins.json", [a.to_dict() for a in self.admins.values()])
        self.storage.save("bookings.json", [b.to_dict() for b in self.bookings.values()])

        assignments = {}
        for booking in self.bookings.values():
            if booking.driver_id:
                assignments[booking.booking_id] = booking.driver_id
        self.storage.save("assignments.json", assignments)

    @staticmethod
    def next_id(prefix, existing):
        numbers = [int(key[1:]) for key in existing if key[1:].isdigit()]
        return prefix + str(max(numbers, default=0) + 1).zfill(3)

    def all_users(self):
        return (list(self.customers.values()) + list(self.drivers.values())
                + list(self.admins.values()))

    def email_in_use(self, email):
        return any(user.email.lower() == email.strip().lower() for user in self.all_users())

    def validate_person(self, name, phone, email, password):
        if not name.strip():
            raise ValueError("Please enter a name.")
        digits = phone.replace(" ", "").replace("+", "").replace("-", "")
        if not digits.isdigit() or not 7 <= len(digits) <= 15:
            raise ValueError("Please enter a valid phone number (7-15 digits).")
        if not EMAIL_PATTERN.match(email.strip()):
            raise ValueError("Please enter a valid email address.")
        if self.email_in_use(email):
            raise ValueError("An account with this email already exists.")
        if len(password) < 6:
            raise ValueError("The password must be at least 6 characters long.")

    @staticmethod
    def validate_trip(pickup, dropoff, date, time):
        if not pickup.strip() or not dropoff.strip():
            raise ValueError("Please enter both a pickup and a drop-off location.")
        if pickup.strip().lower() == dropoff.strip().lower():
            raise ValueError("The pickup and drop-off locations must be different.")
        try:
            start = datetime.strptime(date.strip() + " " + time.strip(),
                                      DATE_FORMAT + " " + TIME_FORMAT)
        except ValueError:
            raise ValueError("Please enter the date as YYYY-MM-DD and the time as HH:MM.")
        if start <= datetime.now():
            raise ValueError("The trip date and time must be in the future.")
        return start

    def register_customer(self, name, address, phone, email, password):
        self.validate_person(name, phone, email, password)
        if not address.strip():
            raise ValueError("Please enter an address.")
        customer_id = self.next_id("C", self.customers)
        customer = Customer(customer_id, name.strip(), email.strip().lower(), phone.strip(),
                            hash_password(password), address.strip())
        self.customers[customer_id] = customer
        self.save()
        return customer

    def add_driver(self, name, phone, email, password, car_model, car_reg):
        self.validate_person(name, phone, email, password)
        if not car_model.strip() or not car_reg.strip():
            raise ValueError("Please enter the car model and registration number.")
        driver_id = self.next_id("D", self.drivers)
        driver = Driver(driver_id, name.strip(), email.strip().lower(), phone.strip(),
                        hash_password(password), car_model.strip(), car_reg.strip().upper())
        self.drivers[driver_id] = driver
        self.save()
        return driver

    def login(self, email, password):
        for user in self.all_users():
            if user.email.lower() == email.strip().lower() and user.check_password(password):
                return user
        return None

    def book_trip(self, customer, pickup, dropoff, date, time):
        self.validate_trip(pickup, dropoff, date, time)
        booking_id = self.next_id("B", self.bookings)
        booking = Booking(booking_id, customer.user_id, pickup.strip(), dropoff.strip(),
                          date.strip(), time.strip())
        self.bookings[booking_id] = booking
        self.save()
        return booking

    def get_customer_booking(self, customer, booking_id):
        booking = self.bookings.get(booking_id)
        if booking is None or booking.customer_id != customer.user_id:
            raise ValueError("Booking not found.")
        return booking

    def update_booking(self, customer, booking_id, pickup, dropoff, date, time):
        booking = self.get_customer_booking(customer, booking_id)
        if not booking.is_upcoming():
            raise ValueError("Only upcoming bookings can be changed.")
        self.validate_trip(pickup, dropoff, date, time)
        booking.pickup = pickup.strip()
        booking.dropoff = dropoff.strip()
        booking.date = date.strip()
        booking.time = time.strip()
        booking.driver_id = None
        booking.status = Booking.PENDING
        self.save()
        return booking

    def cancel_booking(self, customer, booking_id):
        booking = self.get_customer_booking(customer, booking_id)
        if not booking.is_upcoming():
            raise ValueError("Only upcoming bookings can be cancelled.")
        booking.status = Booking.CANCELLED
        booking.driver_id = None
        self.save()
        return booking

    def bookings_for_customer(self, customer):
        found = [b for b in self.bookings.values() if b.customer_id == customer.user_id]
        return sorted(found, key=lambda b: b.start())

    def trips_for_driver(self, driver, upcoming_only=True):
        found = []
        for booking in self.bookings.values():
            if booking.driver_id == driver.user_id:
                if booking.is_upcoming() or not upcoming_only:
                    found.append(booking)
        return sorted(found, key=lambda b: b.start())

    def all_bookings(self):
        return sorted(self.bookings.values(), key=lambda b: b.start())

    def find_clash(self, driver_id, booking):
        for other in self.bookings.values():
            if (other.booking_id != booking.booking_id
                    and other.driver_id == driver_id
                    and other.is_active()
                    and other.overlaps(booking)):
                return other
        return None

    def free_drivers(self, booking):
        return [d for d in self.drivers.values() if self.find_clash(d.user_id, booking) is None]

    def assign_driver(self, booking_id, driver_id):
        booking = self.bookings.get(booking_id)
        if booking is None:
            raise ValueError("Booking not found.")
        if not booking.is_upcoming():
            raise ValueError("Drivers can only be assigned to upcoming, active bookings.")
        driver = self.drivers.get(driver_id)
        if driver is None:
            raise ValueError("Driver not found.")

        clash = self.find_clash(driver_id, booking)
        if clash is not None:
            raise ValueError(driver.name + " already has trip " + clash.booking_id + " on "
                             + clash.date + " at " + clash.time + ". Please choose another driver.")

        booking.driver_id = driver_id
        booking.status = Booking.ASSIGNED
        self.save()
        return booking

    def add_demo_data(self):
        self.add_driver("John Smith", "07111111111", "john@taxi.com", "driver123",
                        "Toyota Prius", "LU21 ABC")
        self.add_driver("Sara Khan", "07222222222", "sara@taxi.com", "driver123",
                        "Skoda Octavia", "LU22 XYZ")
        self.add_driver("Ravi Patel", "07333333333", "ravi@taxi.com", "driver123",
                        "Kia Niro", "LU23 KTN")
        alice = self.register_customer("Alice Brown", "12 Park Street, Luton", "07444444444",
                                       "alice@mail.com", "alice123")
        tomorrow = (datetime.now() + timedelta(days=1)).strftime(DATE_FORMAT)
        next_week = (datetime.now() + timedelta(days=7)).strftime(DATE_FORMAT)
        first = self.book_trip(alice, "Luton Airport", "University of Bedfordshire",
                               tomorrow, "09:00")
        self.book_trip(alice, "12 Park Street", "Luton Train Station", next_week, "17:30")
        self.assign_driver(first.booking_id, "D001")
