import os
import tempfile
import unittest
from datetime import datetime, timedelta

from models import Booking
from taxi_system import TaxiSystem


def day(offset):
    return (datetime.now() + timedelta(days=offset)).strftime("%Y-%m-%d")


class TaxiSystemTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.system = TaxiSystem(self.temp.name, add_demo_data=False)
        self.customer = self.system.register_customer(
            "Test Customer", "1 Test Road, Luton", "07123456789", "customer@test.com", "secret1")
        self.driver1 = self.system.add_driver(
            "Driver One", "07000000001", "one@test.com", "secret1", "Toyota Prius", "AB12 CDE")
        self.driver2 = self.system.add_driver(
            "Driver Two", "07000000002", "two@test.com", "secret1", "Kia Niro", "XY34 ZZZ")

    def tearDown(self):
        self.temp.cleanup()

    def test_01_register_customer(self):
        self.assertEqual(self.customer.user_id, "C001")
        self.assertIn("C001", self.system.customers)

    def test_02_password_is_not_saved_as_plain_text(self):
        self.assertNotEqual(self.customer.password_hash, "secret1")
        self.assertTrue(self.customer.check_password("secret1"))

    def test_03_register_rejects_duplicate_email(self):
        with self.assertRaises(ValueError):
            self.system.register_customer("Someone", "Addr", "07123456780",
                                          "CUSTOMER@test.com", "secret1")

    def test_04_register_rejects_bad_details(self):
        bad_inputs = [
            ("", "Addr", "07123456789", "a@b.com", "secret1"),
            ("Name", "", "07123456789", "a@b.com", "secret1"),
            ("Name", "Addr", "12ab", "a@b.com", "secret1"),
            ("Name", "Addr", "07123456789", "not-an-email", "secret1"),
            ("Name", "Addr", "07123456789", "a@b.com", "123"),
        ]
        for details in bad_inputs:
            with self.assertRaises(ValueError, msg=str(details)):
                self.system.register_customer(*details)

    def test_05_all_three_roles_can_log_in(self):
        self.assertEqual(self.system.login("customer@test.com", "secret1").role, "Customer")
        self.assertEqual(self.system.login("one@test.com", "secret1").role, "Driver")
        self.assertEqual(self.system.login("admin@taxi.com", "admin123").role, "Admin")

    def test_06_login_fails_with_wrong_password(self):
        self.assertIsNone(self.system.login("customer@test.com", "wrong"))
        self.assertIsNone(self.system.login("nobody@test.com", "secret1"))

    def test_07_book_trip(self):
        booking = self.system.book_trip(self.customer, "Luton Airport", "Town Centre", day(1), "10:00")
        self.assertEqual(booking.booking_id, "B001")
        self.assertEqual(booking.status, Booking.PENDING)
        self.assertEqual(self.system.bookings_for_customer(self.customer), [booking])

    def test_08_cannot_book_in_the_past(self):
        with self.assertRaises(ValueError):
            self.system.book_trip(self.customer, "A", "B", day(-1), "10:00")

    def test_09_booking_rejects_bad_details(self):
        bad_trips = [
            ("", "B", day(1), "10:00"),
            ("Same", "same", day(1), "10:00"),
            ("A", "B", "25/12/2030", "10:00"),
            ("A", "B", day(1), "25:99"),
        ]
        for trip in bad_trips:
            with self.assertRaises(ValueError, msg=str(trip)):
                self.system.book_trip(self.customer, *trip)

    def test_10_update_booking(self):
        booking = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        self.system.update_booking(self.customer, booking.booking_id, "C", "D", day(2), "12:30")
        self.assertEqual((booking.pickup, booking.dropoff, booking.date, booking.time),
                         ("C", "D", day(2), "12:30"))

    def test_11_updating_an_assigned_booking_removes_the_driver(self):
        booking = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        self.system.assign_driver(booking.booking_id, self.driver1.user_id)
        self.system.update_booking(self.customer, booking.booking_id, "A", "B", day(1), "15:00")
        self.assertIsNone(booking.driver_id)
        self.assertEqual(booking.status, Booking.PENDING)

    def test_12_cancel_booking(self):
        booking = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        self.system.cancel_booking(self.customer, booking.booking_id)
        self.assertEqual(booking.status, Booking.CANCELLED)
        with self.assertRaises(ValueError):
            self.system.cancel_booking(self.customer, booking.booking_id)

    def test_13_customer_cannot_change_someone_elses_booking(self):
        other = self.system.register_customer("Other", "Addr", "07999999999", "o@test.com", "secret1")
        booking = self.system.book_trip(other, "A", "B", day(1), "10:00")
        with self.assertRaises(ValueError):
            self.system.cancel_booking(self.customer, booking.booking_id)

    def test_14_admin_assigns_driver_and_driver_sees_trip(self):
        booking = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        self.system.assign_driver(booking.booking_id, self.driver1.user_id)
        self.assertEqual(booking.status, Booking.ASSIGNED)
        self.assertEqual(self.system.trips_for_driver(self.driver1), [booking])
        self.assertEqual(self.system.trips_for_driver(self.driver2), [])

    def test_15_no_overlapping_bookings_for_the_same_driver(self):
        first = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        second = self.system.book_trip(self.customer, "C", "D", day(1), "10:30")
        self.system.assign_driver(first.booking_id, self.driver1.user_id)
        with self.assertRaises(ValueError):
            self.system.assign_driver(second.booking_id, self.driver1.user_id)
        self.system.assign_driver(second.booking_id, self.driver2.user_id)

    def test_16_back_to_back_trips_are_allowed(self):
        first = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        second = self.system.book_trip(self.customer, "C", "D", day(1), "11:00")
        self.system.assign_driver(first.booking_id, self.driver1.user_id)
        self.system.assign_driver(second.booking_id, self.driver1.user_id)
        self.assertEqual(len(self.system.trips_for_driver(self.driver1)), 2)

    def test_17_cancelled_booking_frees_the_driver(self):
        first = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        second = self.system.book_trip(self.customer, "C", "D", day(1), "10:30")
        self.system.assign_driver(first.booking_id, self.driver1.user_id)
        self.system.cancel_booking(self.customer, first.booking_id)
        self.system.assign_driver(second.booking_id, self.driver1.user_id)
        self.assertEqual(second.driver_id, self.driver1.user_id)

    def test_18_free_drivers_list(self):
        first = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        second = self.system.book_trip(self.customer, "C", "D", day(1), "10:15")
        self.system.assign_driver(first.booking_id, self.driver1.user_id)
        self.assertEqual(self.system.free_drivers(second), [self.driver2])

    def test_19_cannot_assign_cancelled_booking_or_unknown_driver(self):
        booking = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        with self.assertRaises(ValueError):
            self.system.assign_driver(booking.booking_id, "D999")
        self.system.cancel_booking(self.customer, booking.booking_id)
        with self.assertRaises(ValueError):
            self.system.assign_driver(booking.booking_id, self.driver1.user_id)

    def test_20_data_is_saved_and_reloaded(self):
        booking = self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        self.system.assign_driver(booking.booking_id, self.driver1.user_id)

        reloaded = TaxiSystem(self.temp.name, add_demo_data=False)
        self.assertIn("C001", reloaded.customers)
        self.assertEqual(len(reloaded.drivers), 2)
        self.assertEqual(reloaded.bookings["B001"].driver_id, "D001")
        self.assertEqual(reloaded.bookings["B001"].status, Booking.ASSIGNED)
        self.assertIsNotNone(reloaded.login("customer@test.com", "secret1"))

    def test_21_separate_files_are_created(self):
        self.system.book_trip(self.customer, "A", "B", day(1), "10:00")
        for name in ["customers.json", "drivers.json", "admins.json",
                     "bookings.json", "assignments.json"]:
            self.assertTrue(os.path.exists(os.path.join(self.temp.name, name)), name)

    def test_22_damaged_file_does_not_crash_the_system(self):
        with open(os.path.join(self.temp.name, "bookings.json"), "w") as file:
            file.write("this is not valid JSON {{{")
        reloaded = TaxiSystem(self.temp.name, add_demo_data=False)
        self.assertEqual(reloaded.bookings, {})

    def test_23_demo_data_on_first_run(self):
        with tempfile.TemporaryDirectory() as folder:
            demo = TaxiSystem(folder)
            self.assertEqual(len(demo.drivers), 3)
            self.assertIsNotNone(demo.login("alice@mail.com", "alice123"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
