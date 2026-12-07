import sys
from getpass import getpass as hidden_input

from taxi_system import TaxiSystem


def getpass(prompt):
    if sys.stdin.isatty():
        return hidden_input(prompt)
    return input(prompt)


def title(text):
    print("\n" + "=" * 60)
    print("  " + text)
    print("=" * 60)


def print_bookings(system, bookings):
    if not bookings:
        print("  No bookings to show.")
        return
    print("  {:<6}{:<12}{:<7}{:<22}{:<22}{:<11}{}".format(
        "ID", "Date", "Time", "Pickup", "Drop-off", "Status", "Driver"))
    print("  " + "-" * 92)
    for b in bookings:
        driver = system.drivers.get(b.driver_id)
        driver_name = driver.name if driver else "-"
        print("  {:<6}{:<12}{:<7}{:<22}{:<22}{:<11}{}".format(
            b.booking_id, b.date, b.time, b.pickup[:20], b.dropoff[:20], b.status, driver_name))


def ask_trip_details():
    pickup = input("  Pickup location: ")
    dropoff = input("  Drop-off location: ")
    date = input("  Date (YYYY-MM-DD): ")
    time = input("  Time (HH:MM, 24-hour): ")
    return pickup, dropoff, date, time


def run_action(action):
    try:
        action()
    except ValueError as error:
        print("  Error: " + str(error))


def customer_menu(system, customer):
    while True:
        title("Customer menu - " + customer.name)
        print("  1. Book a taxi")
        print("  2. View my bookings")
        print("  3. Update a booking")
        print("  4. Cancel a booking")
        print("  0. Log out")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            def book():
                booking = system.book_trip(customer, *ask_trip_details())
                print("  Booked! Your booking ID is " + booking.booking_id + ".")
            run_action(book)
        elif choice == "2":
            print_bookings(system, system.bookings_for_customer(customer))
        elif choice == "3":
            def update():
                booking_id = input("  Booking ID to update: ").strip().upper()
                system.get_customer_booking(customer, booking_id)
                print("  Enter the new trip details:")
                system.update_booking(customer, booking_id, *ask_trip_details())
                print("  Booking updated. It will be given a driver again by the admin.")
            run_action(update)
        elif choice == "4":
            def cancel():
                booking_id = input("  Booking ID to cancel: ").strip().upper()
                system.cancel_booking(customer, booking_id)
                print("  Booking " + booking_id + " has been cancelled.")
            run_action(cancel)
        elif choice == "0":
            return
        else:
            print("  Please choose a number from the menu.")


def driver_menu(system, driver):
    while True:
        title("Driver menu - " + driver.name)
        print("  1. View my upcoming trips")
        print("  2. View all my trips (including past)")
        print("  0. Log out")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            print_bookings(system, system.trips_for_driver(driver))
        elif choice == "2":
            print_bookings(system, system.trips_for_driver(driver, upcoming_only=False))
        elif choice == "0":
            return
        else:
            print("  Please choose a number from the menu.")


def admin_menu(system, admin):
    while True:
        title("Administrator menu - " + admin.name)
        print("  1. View all bookings")
        print("  2. Assign a driver to a booking")
        print("  3. View drivers")
        print("  4. Add a driver")
        print("  5. View customers")
        print("  0. Log out")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            print_bookings(system, system.all_bookings())
        elif choice == "2":
            def assign():
                booking_id = input("  Booking ID: ").strip().upper()
                booking = system.bookings.get(booking_id)
                if booking is None:
                    raise ValueError("Booking not found.")
                free = system.free_drivers(booking)
                print("  Drivers free at that time: "
                      + (", ".join(d.user_id + " " + d.name for d in free) or "none"))
                driver_id = input("  Driver ID: ").strip().upper()
                system.assign_driver(booking_id, driver_id)
                print("  Driver assigned to booking " + booking_id + ".")
            run_action(assign)
        elif choice == "3":
            for d in system.drivers.values():
                print("  {:<6}{:<20}{:<16}{:<18}{}".format(
                    d.user_id, d.name, d.phone, d.car_model, d.car_reg))
        elif choice == "4":
            def add():
                driver = system.add_driver(input("  Name: "), input("  Phone: "),
                                           input("  Email: "), getpass("  Password: "),
                                           input("  Car model: "), input("  Car registration: "))
                print("  Driver " + driver.user_id + " added.")
            run_action(add)
        elif choice == "5":
            for c in system.customers.values():
                print("  {:<6}{:<20}{:<16}{:<26}{}".format(
                    c.user_id, c.name, c.phone, c.email, c.address))
        elif choice == "0":
            return
        else:
            print("  Please choose a number from the menu.")


def run_text_menu(system):
    while True:
        title("TAXI BOOKING SYSTEM")
        print("  1. Log in")
        print("  2. Register as a new customer")
        print("  0. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            user = system.login(input("  Email: "), getpass("  Password: "))
            if user is None:
                print("  Wrong email or password.")
            elif user.role == "Customer":
                customer_menu(system, user)
            elif user.role == "Driver":
                driver_menu(system, user)
            else:
                admin_menu(system, user)
        elif choice == "2":
            def register():
                customer = system.register_customer(
                    input("  Full name: "), input("  Address: "), input("  Phone: "),
                    input("  Email: "), getpass("  Password (min 6 characters): "))
                print("  Welcome " + customer.name + "! You can now log in.")
            run_action(register)
        elif choice == "0":
            system.save()
            print("Data saved. Goodbye!")
            return
        else:
            print("  Please choose a number from the menu.")


if __name__ == "__main__":
    run_text_menu(TaxiSystem())
