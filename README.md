# CityCab – Taxi Booking System

A Python taxi booking system with **three types of user** (customer, driver, administrator),
a **Tkinter GUI**, a **text-based menu**, and data saved in **text (JSON) files**.

## How to run

You only need Python 3 (Tkinter comes with Python on Windows). There is nothing to install.

| What | Command |
|---|---|
| GUI version | `python main.py` |
| Text menu version | `python main.py --text` |
| Automated tests | `python -m unittest -v test_taxi_system` |
| Redraw UML diagrams (needs Pillow) | `python diagrams/source/draw_diagrams.py` |

## Demo accounts (created automatically the first time)

| Role | Email | Password |
|---|---|---|
| Administrator | admin@taxi.com | admin123 |
| Driver | john@taxi.com (also sara@taxi.com, ravi@taxi.com) | driver123 |
| Customer | alice@mail.com | alice123 |

To start again with fresh demo data, delete the `data` folder.

## Files

| File | What it does |
|---|---|
| `main.py` | Starts the program (GUI, or text menu with `--text`) |
| `models.py` | The classes: `User` → `Customer`, `Driver`, `Admin`, and `Booking` |
| `storage.py` | `Storage` class that reads and writes the JSON text files |
| `taxi_system.py` | `TaxiSystem` class: all rules (register, login, book, cancel, assign, overlap check) |
| `text_menu.py` | The text-based menu |
| `gui.py` | The Tkinter graphical interface |
| `test_taxi_system.py` | 23 automated tests |
| `data/` | `customers.json`, `drivers.json`, `admins.json`, `bookings.json`, `assignments.json` |
| `diagrams/` | Use case, activity and class diagrams (PNG + PlantUML source) |
| `docs/` | Design notes, test log and screenshots to help write the report |

## Requirements checklist

| Requirement | Where |
|---|---|
| Customer registers with name, address, phone, email | `TaxiSystem.register_customer` · GUI register screen |
| Customer books with pickup, drop-off, date, time | `TaxiSystem.book_trip` · "Book a Trip" page |
| Customer views, updates and cancels bookings | `bookings_for_customer`, `update_booking`, `cancel_booking` · "My Bookings" |
| Driver logs in and views assigned trips | `trips_for_driver` · "Upcoming Trips" / "Trip History" |
| Admin views all bookings and assigns drivers | `all_bookings`, `assign_driver` · "All Bookings" |
| No two bookings overlap for the same driver | `Booking.overlaps`, `TaxiSystem.find_clash` |
| All roles log in | One `TaxiSystem.login` method for every role |
| Data in text files, saved and reloaded | `Storage` + `TaxiSystem.save/load` (saved after every change and on exit) |
| Text-based menu | `text_menu.py` |
| GUI (extra marks) | `gui.py` |
