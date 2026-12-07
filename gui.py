import ctypes
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import messagebox, ttk

from models import DATE_FORMAT

DARK = "#1E2235"
DARK_LIGHT = "#2C3352"
YELLOW = "#FFC531"
BG = "#F4F5FA"
WHITE = "#FFFFFF"
TEXT = "#1E2235"
MUTED = "#6B7280"
BORDER = "#E3E5EC"
FONT = "Segoe UI"

STATUS_COLOURS = {
    "Pending": "#FFF5D9",
    "Assigned": "#E5F7EC",
    "Cancelled": "#EFEFF3",
    "Past": "#F7F7FA",
}

TIMES = ["{:02d}:{:02d}".format(h, m) for h in range(24) for m in (0, 15, 30, 45)]


def setup_styles(root, scale):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(".", font=(FONT, 10))

    style.configure("TEntry", padding=7, fieldbackground=WHITE, bordercolor=BORDER,
                    lightcolor=BORDER, darkcolor=BORDER)
    style.map("TEntry", bordercolor=[("focus", YELLOW)], lightcolor=[("focus", YELLOW)])
    style.configure("TCombobox", padding=6, fieldbackground=WHITE, bordercolor=BORDER,
                    lightcolor=BORDER, darkcolor=BORDER, arrowcolor=MUTED, background=WHITE)
    style.map("TCombobox", fieldbackground=[("readonly", WHITE)],
              bordercolor=[("focus", YELLOW)], lightcolor=[("focus", YELLOW)])

    for name, bg, fg, hover in [("Primary", YELLOW, DARK, "#FFB300"),
                                ("Dark", DARK, WHITE, DARK_LIGHT),
                                ("Light", "#ECEEF3", TEXT, "#DFE2EA"),
                                ("Danger", "#FDECEC", "#C62828", "#FAD6D6"),
                                ("Sidebar", DARK_LIGHT, WHITE, "#3A4268")]:
        style.configure(name + ".TButton", font=(FONT, 10, "bold"), background=bg, foreground=fg,
                        borderwidth=0, focusthickness=0, padding=(18, 9))
        style.map(name + ".TButton", background=[("active", hover)])

    style.configure("Treeview", rowheight=int(34 * scale), background=WHITE,
                    fieldbackground=WHITE, borderwidth=0, font=(FONT, 10),
                    bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER)
    style.configure("Treeview.Heading", font=(FONT, 9, "bold"), background="#F0F1F6",
                    foreground=MUTED, relief="flat", padding=(8, 8))
    style.map("Treeview.Heading", background=[("active", "#E6E8F0")])
    style.map("Treeview", background=[("selected", DARK)], foreground=[("selected", WHITE)])


class TaxiApp:
    def __init__(self, root, system, scale=1.0):
        self.root = root
        self.system = system
        self.scale = scale
        self.user = None
        self.nav_buttons = {}
        root.title("CityCab - Taxi Booking System")
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.show_login()

    def on_close(self):
        self.system.save()
        self.root.destroy()

    @staticmethod
    def clear(frame):
        for widget in frame.winfo_children():
            widget.destroy()

    @staticmethod
    def label(parent, text, size=10, bold=False, color=TEXT, bg=WHITE, **options):
        return tk.Label(parent, text=text, font=(FONT, size, "bold" if bold else "normal"),
                        fg=color, bg=bg, **options)

    def link(self, parent, text, command, bg=WHITE):
        link = self.label(parent, text, 10, True, "#B7791F", bg, cursor="hand2")
        link.bind("<Button-1>", lambda event: command())
        return link

    def field(self, parent, text, row, column=0, value="", show="", width=28,
              options=None, span=1):
        self.label(parent, text, 8, True, MUTED).grid(row=row, column=column, columnspan=span,
                                                      sticky="w", pady=(12, 4), padx=(0, 14))
        if options:
            box = ttk.Combobox(parent, values=options, width=width, font=(FONT, 10))
        else:
            box = ttk.Entry(parent, show=show, width=width, font=(FONT, 10))
        box.insert(0, value)
        box.grid(row=row + 1, column=column, columnspan=span, sticky="ew", padx=(0, 14))
        return box

    @staticmethod
    def card(parent, padx=24, pady=20):
        return tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightcolor=BORDER,
                        highlightthickness=1, padx=padx, pady=pady)

    def checker_strip(self, parent, bg, squares=12, size=9):
        size = int(size * self.scale)
        canvas = tk.Canvas(parent, width=squares * size, height=size * 2, bg=bg,
                           highlightthickness=0)
        for col in range(squares):
            for row in range(2):
                if (col + row) % 2 == 0:
                    canvas.create_rectangle(col * size, row * size, (col + 1) * size,
                                            (row + 1) * size, fill=YELLOW, outline="")
        return canvas

    def table(self, parent, columns, height=10):
        frame = tk.Frame(parent, bg=WHITE)
        frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=height,
                            selectmode="browse")
        narrow = {"ID": 60, "Date": 100, "Time": 65, "Status": 115, "Trips": 60,
                  "Bookings": 85, "Phone": 115, "Reg": 95}
        for name in columns:
            tree.heading(name, text=name.upper(), anchor="w")
            width = narrow.get(name, 110)
            tree.column(name, width=int(width * self.scale), anchor="w",
                        stretch=name not in narrow)
        for status, colour in STATUS_COLOURS.items():
            tree.tag_configure(status, background=colour)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        return tree

    def booking_values(self, booking):
        customer = self.system.customers.get(booking.customer_id)
        driver = self.system.drivers.get(booking.driver_id)
        status = booking.status
        if booking.is_active() and not booking.is_upcoming():
            status = "Past"
        return {
            "ID": booking.booking_id,
            "Date": booking.date,
            "Time": booking.time,
            "Pickup": booking.pickup,
            "Drop-off": booking.dropoff,
            "Customer": customer.name if customer else "-",
            "Phone": customer.phone if customer else "-",
            "Driver": driver.name if driver else "Not assigned yet",
            "Car": driver.car_model + " · " + driver.car_reg if driver else "-",
            "Status": "●  " + status,
            "tag": status,
        }

    def fill_bookings(self, tree, bookings):
        tree.delete(*tree.get_children())
        for booking in bookings:
            values = self.booking_values(booking)
            tree.insert("", "end", iid=booking.booking_id,
                        values=[values[column] for column in tree["columns"]],
                        tags=(values["tag"],))

    def page_header(self, title, subtitle):
        header = tk.Frame(self.content, bg=BG)
        header.pack(fill="x", padx=36, pady=(30, 18))
        self.label(header, title, 22, True, bg=BG).pack(anchor="w")
        self.label(header, subtitle, 10, color=MUTED, bg=BG).pack(anchor="w")

    def stat_cards(self, items):
        row = tk.Frame(self.content, bg=BG)
        row.pack(fill="x", padx=36, pady=(0, 18))
        for i, (text, value, colour) in enumerate(items):
            box = self.card(row, padx=20, pady=14)
            box.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 14, 0))
            row.columnconfigure(i, weight=1)
            tk.Frame(box, bg=colour, height=4, width=int(36 * self.scale)).pack(anchor="w")
            self.label(box, str(value), 20, True).pack(anchor="w", pady=(8, 0))
            self.label(box, text, 9, color=MUTED).pack(anchor="w")

    def selected_booking(self, tree):
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("No booking selected", "Please click a booking in the table first.")
            return None
        return self.system.bookings[selection[0]]

    def brand_panel(self):
        panel = tk.Frame(self.root, bg=DARK, width=int(420 * self.scale))
        panel.pack(side="left", fill="y")
        panel.pack_propagate(False)
        inner = tk.Frame(panel, bg=DARK)
        inner.place(x=int(48 * self.scale), rely=0.45, anchor="w")
        self.checker_strip(inner, DARK).pack(anchor="w")
        self.label(inner, "CityCab", 34, True, WHITE, DARK).pack(anchor="w", pady=(16, 0))
        self.label(inner, "Taxi Booking System", 14, False, YELLOW, DARK).pack(anchor="w")
        for line in ["Book a taxi in seconds", "Drivers see their trips instantly",
                     "Admins keep every driver on schedule"]:
            self.label(inner, "✓   " + line, 11, False, "#B8BDD3", DARK).pack(anchor="w", pady=(14, 0))

    def show_login(self):
        self.user = None
        self.clear(self.root)
        self.brand_panel()
        right = tk.Frame(self.root, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        box = self.card(right, padx=40, pady=36)
        box.place(relx=0.5, rely=0.5, anchor="center")

        self.label(box, "Welcome back", 20, True).grid(row=0, column=0, sticky="w")
        self.label(box, "Log in as a customer, driver or administrator", 10,
                   color=MUTED).grid(row=1, column=0, sticky="w", pady=(2, 6))
        email = self.field(box, "EMAIL", 2, width=36)
        password = self.field(box, "PASSWORD", 4, show="•", width=36)

        def do_login(event=None):
            user = self.system.login(email.get(), password.get())
            if user is None:
                messagebox.showerror("Login failed", "Wrong email or password. Please try again.")
                return
            self.user = user
            self.show_dashboard()

        ttk.Button(box, text="Log in", style="Primary.TButton",
                   command=do_login).grid(row=6, column=0, sticky="ew", padx=(0, 14), pady=(22, 12))
        row = tk.Frame(box, bg=WHITE)
        row.grid(row=7, column=0, sticky="w")
        self.label(row, "New customer?", color=MUTED).pack(side="left")
        self.link(row, "Create an account", self.show_register).pack(side="left", padx=4)

        demo = tk.Frame(box, bg="#F6F7FB", padx=12, pady=10)
        demo.grid(row=8, column=0, sticky="ew", padx=(0, 14), pady=(22, 0))
        self.label(demo, "DEMO ACCOUNTS", 8, True, MUTED, "#F6F7FB").pack(anchor="w")
        for text in ["Admin:      admin@taxi.com  /  admin123",
                     "Driver:      john@taxi.com  /  driver123",
                     "Customer:  alice@mail.com  /  alice123"]:
            self.label(demo, text, 9, color=MUTED, bg="#F6F7FB").pack(anchor="w")

        email.bind("<Return>", do_login)
        password.bind("<Return>", do_login)
        email.focus()

    def show_register(self):
        self.clear(self.root)
        self.brand_panel()
        right = tk.Frame(self.root, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        box = self.card(right, padx=40, pady=32)
        box.place(relx=0.5, rely=0.5, anchor="center")

        self.label(box, "Create your account", 20, True).grid(row=0, column=0, columnspan=2, sticky="w")
        self.label(box, "Register as a customer to start booking taxis", 10,
                   color=MUTED).grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 4))
        name = self.field(box, "FULL NAME", 2, 0)
        phone = self.field(box, "PHONE NUMBER", 2, 1)
        email = self.field(box, "EMAIL", 4, 0)
        address = self.field(box, "ADDRESS", 4, 1)
        password = self.field(box, "PASSWORD (MIN 6 CHARACTERS)", 6, 0, show="•")
        confirm = self.field(box, "CONFIRM PASSWORD", 6, 1, show="•")

        def do_register():
            if password.get() != confirm.get():
                messagebox.showerror("Passwords do not match", "Please type the same password twice.")
                return
            try:
                customer = self.system.register_customer(name.get(), address.get(), phone.get(),
                                                         email.get(), password.get())
            except ValueError as error:
                messagebox.showerror("Please check your details", str(error))
                return
            messagebox.showinfo("Welcome!", "Account created for " + customer.name + ".")
            self.user = customer
            self.show_dashboard()

        ttk.Button(box, text="Create account", style="Primary.TButton",
                   command=do_register).grid(row=8, column=0, columnspan=2, sticky="ew",
                                             padx=(0, 14), pady=(24, 12))
        row = tk.Frame(box, bg=WHITE)
        row.grid(row=9, column=0, columnspan=2, sticky="w")
        self.label(row, "Already have an account?", color=MUTED).pack(side="left")
        self.link(row, "Log in", self.show_login).pack(side="left", padx=4)
        name.focus()

    def pages(self):
        if self.user.role == "Customer":
            return {"Book a Trip": self.page_book_trip, "My Bookings": self.page_my_bookings}
        if self.user.role == "Driver":
            return {"Upcoming Trips": self.page_driver_upcoming,
                    "Trip History": self.page_driver_history}
        return {"All Bookings": self.page_all_bookings, "Drivers": self.page_drivers,
                "Customers": self.page_customers}

    def show_dashboard(self):
        self.clear(self.root)
        sidebar = tk.Frame(self.root, bg=DARK, width=int(240 * self.scale))
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        top = tk.Frame(sidebar, bg=DARK)
        top.pack(fill="x", padx=24, pady=(28, 30))
        self.checker_strip(top, DARK, squares=8, size=7).pack(anchor="w")
        self.label(top, "CityCab", 20, True, WHITE, DARK).pack(anchor="w", pady=(8, 0))
        self.label(top, self.user.role.upper() + " PORTAL", 8, True, YELLOW, DARK).pack(anchor="w")

        self.nav_buttons = {}
        for name in self.pages():
            button = tk.Button(sidebar, text=name, anchor="w", font=(FONT, 11), relief="flat",
                               bd=0, bg=DARK, fg="#C9CDE0", activebackground=DARK_LIGHT,
                               activeforeground=WHITE, cursor="hand2", padx=26, pady=11,
                               command=lambda page=name: self.open_page(page))
            button.pack(fill="x")
            self.nav_buttons[name] = button

        bottom = tk.Frame(sidebar, bg=DARK)
        bottom.pack(side="bottom", fill="x", padx=24, pady=24)
        self.label(bottom, self.user.name, 11, True, WHITE, DARK).pack(anchor="w")
        self.label(bottom, self.user.email, 9, False, "#9AA0B8", DARK).pack(anchor="w")
        ttk.Button(bottom, text="Log out", style="Sidebar.TButton",
                   command=self.show_login).pack(fill="x", pady=(14, 0))

        self.content = tk.Frame(self.root, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)
        self.open_page(list(self.pages())[0])

    def open_page(self, name, *args):
        for page_name, button in self.nav_buttons.items():
            chosen = page_name == name
            button.configure(bg=DARK_LIGHT if chosen else DARK, fg=YELLOW if chosen else "#C9CDE0")
        self.clear(self.content)
        self.pages()[name](*args)

    def page_book_trip(self, booking=None):
        editing = booking is not None
        if editing:
            self.page_header("Edit Booking " + booking.booking_id, "Change the details of your trip")
        else:
            self.page_header("Book a Trip", "Where are you going? We'll find you a driver.")

        body = tk.Frame(self.content, bg=BG)
        body.pack(fill="x", padx=36, anchor="n")
        form = self.card(body, padx=30, pady=24)
        form.pack(side="left", anchor="n")

        tomorrow = (datetime.now() + timedelta(days=1)).strftime(DATE_FORMAT)
        pickup = self.field(form, "PICKUP LOCATION", 0, value=booking.pickup if editing else "",
                            width=44, span=2)
        dropoff = self.field(form, "DROP-OFF LOCATION", 2, value=booking.dropoff if editing else "",
                             width=44, span=2)
        date = self.field(form, "DATE  (YYYY-MM-DD)", 4, 0,
                          value=booking.date if editing else tomorrow, width=20)
        time = self.field(form, "TIME", 4, 1, value=booking.time if editing else "09:00",
                          width=16, options=TIMES)

        def submit():
            try:
                if editing:
                    self.system.update_booking(self.user, booking.booking_id, pickup.get(),
                                               dropoff.get(), date.get(), time.get())
                    messagebox.showinfo("Booking updated", "Your booking has been updated.\n"
                                        "An administrator will assign a driver again.")
                else:
                    new = self.system.book_trip(self.user, pickup.get(), dropoff.get(),
                                                date.get(), time.get())
                    messagebox.showinfo("Taxi booked", "Booking " + new.booking_id + " confirmed for "
                                        + new.date + " at " + new.time
                                        + ".\nA driver will be assigned soon.")
                self.open_page("My Bookings")
            except ValueError as error:
                messagebox.showerror("Please check your details", str(error))

        buttons = tk.Frame(form, bg=WHITE)
        buttons.grid(row=6, column=0, columnspan=2, sticky="w", pady=(24, 0))
        ttk.Button(buttons, text="Save changes" if editing else "Book taxi",
                   style="Primary.TButton", command=submit).pack(side="left")
        if editing:
            ttk.Button(buttons, text="Back", style="Light.TButton",
                       command=lambda: self.open_page("My Bookings")).pack(side="left", padx=10)

        info = self.card(body, padx=26, pady=24)
        info.pack(side="left", anchor="n", padx=(20, 0))
        self.label(info, "How it works", 12, True).pack(anchor="w", pady=(0, 8))
        steps = ["Enter your pickup, drop-off,\ndate and time.",
                 "An administrator assigns\na free driver.",
                 "Your driver and car appear\nin My Bookings."]
        for number, text in enumerate(steps, start=1):
            row = tk.Frame(info, bg=WHITE)
            row.pack(anchor="w", pady=8)
            self.label(row, str(number), 11, True, DARK, YELLOW, width=2).pack(side="left", anchor="n")
            self.label(row, text, 10, color=MUTED, justify="left").pack(side="left", padx=12)

    def page_my_bookings(self):
        self.page_header("My Bookings", "View, change or cancel your trips")
        my_bookings = self.system.bookings_for_customer(self.user)
        self.stat_cards([
            ("Upcoming trips", sum(b.is_upcoming() for b in my_bookings), YELLOW),
            ("Driver assigned", sum(b.is_upcoming() and b.driver_id is not None
                                    for b in my_bookings), "#22C55E"),
            ("Total bookings", len(my_bookings), "#6366F1"),
        ])
        box = self.card(self.content)
        box.pack(fill="both", expand=True, padx=36, pady=(0, 30))

        buttons = tk.Frame(box, bg=WHITE)
        buttons.pack(side="bottom", fill="x", pady=(16, 0))
        tree = self.table(box, ["ID", "Date", "Time", "Pickup", "Drop-off", "Driver", "Car", "Status"])
        self.fill_bookings(tree, my_bookings)

        def edit():
            booking = self.selected_booking(tree)
            if booking is None:
                return
            if not booking.is_upcoming():
                messagebox.showerror("Cannot edit", "Only upcoming bookings can be changed.")
                return
            self.open_page("Book a Trip", booking)

        def cancel():
            booking = self.selected_booking(tree)
            if booking is None:
                return
            if not messagebox.askyesno("Cancel booking",
                                       "Cancel booking " + booking.booking_id + " on "
                                       + booking.date + " at " + booking.time + "?"):
                return
            try:
                self.system.cancel_booking(self.user, booking.booking_id)
                self.open_page("My Bookings")
            except ValueError as error:
                messagebox.showerror("Cannot cancel", str(error))

        ttk.Button(buttons, text="Edit selected", style="Dark.TButton", command=edit).pack(side="left")
        ttk.Button(buttons, text="Cancel selected", style="Danger.TButton",
                   command=cancel).pack(side="left", padx=10)

    def page_driver_upcoming(self):
        trips = self.system.trips_for_driver(self.user)
        self.page_header("Upcoming Trips", "The trips the administrator has assigned to you")
        next_trip = trips[0].date + "  " + trips[0].time if trips else "None"
        self.stat_cards([("Upcoming trips", len(trips), YELLOW),
                         ("Next trip", next_trip, "#22C55E"),
                         ("Your car", self.user.car_model + " · " + self.user.car_reg, "#6366F1")])
        box = self.card(self.content)
        box.pack(fill="both", expand=True, padx=36, pady=(0, 30))
        tree = self.table(box, ["ID", "Date", "Time", "Pickup", "Drop-off", "Customer", "Phone", "Status"])
        self.fill_bookings(tree, trips)

    def page_driver_history(self):
        self.page_header("Trip History", "Every trip you have been assigned, past and upcoming")
        box = self.card(self.content)
        box.pack(fill="both", expand=True, padx=36, pady=(0, 30))
        tree = self.table(box, ["ID", "Date", "Time", "Pickup", "Drop-off", "Customer", "Status"])
        self.fill_bookings(tree, self.system.trips_for_driver(self.user, upcoming_only=False))

    def page_all_bookings(self):
        self.page_header("All Bookings", "Select a booking, then choose a free driver to assign")
        bookings = self.system.all_bookings()
        self.stat_cards([
            ("Total bookings", len(bookings), "#6366F1"),
            ("Waiting for a driver", sum(b.is_upcoming() and b.driver_id is None for b in bookings),
             YELLOW),
            ("Upcoming with driver", sum(b.is_upcoming() and b.driver_id is not None
                                         for b in bookings), "#22C55E"),
            ("Drivers", len(self.system.drivers), "#0EA5E9"),
        ])
        box = self.card(self.content)
        box.pack(fill="both", expand=True, padx=36, pady=(0, 30))

        top = tk.Frame(box, bg=WHITE)
        top.pack(fill="x", pady=(0, 12))
        self.label(top, "Show:", color=MUTED).pack(side="left")
        status_filter = ttk.Combobox(top, values=["All", "Pending", "Assigned", "Cancelled"],
                                     state="readonly", width=12)
        status_filter.set("All")
        status_filter.pack(side="left", padx=8)

        assign_bar = tk.Frame(box, bg="#F6F7FB", padx=16, pady=12)
        assign_bar.pack(side="bottom", fill="x", pady=(16, 0))
        info = self.label(assign_bar, "Click a booking in the table to assign a driver.",
                          10, color=MUTED, bg="#F6F7FB")
        info.pack(side="left")
        assign_button = ttk.Button(assign_bar, text="Assign driver", style="Primary.TButton")
        assign_button.pack(side="right")
        driver_choice = ttk.Combobox(assign_bar, state="readonly", width=34)
        driver_choice.pack(side="right", padx=10)

        tree = self.table(box, ["ID", "Date", "Time", "Customer", "Pickup", "Drop-off",
                                "Driver", "Status"])

        def refresh(event=None):
            chosen = status_filter.get()
            shown = [b for b in bookings if chosen == "All" or b.status == chosen]
            self.fill_bookings(tree, shown)

        def on_select(event=None):
            selection = tree.selection()
            if not selection:
                return
            booking = self.system.bookings[selection[0]]
            driver_choice.set("")
            if not booking.is_upcoming():
                driver_choice["values"] = []
                info.configure(text=booking.booking_id + " is cancelled or in the past.")
                return
            free = self.system.free_drivers(booking)
            driver_choice["values"] = [d.user_id + "  -  " + d.name + "  (" + d.car_model + ")"
                                       for d in free]
            info.configure(text=booking.booking_id + "   " + booking.date + "  " + booking.time
                           + "   ·   " + str(len(free)) + " driver(s) free at this time")

        def assign():
            booking = self.selected_booking(tree)
            if booking is None:
                return
            if not driver_choice.get():
                messagebox.showwarning("No driver chosen", "Please choose a driver from the list.")
                return
            driver_id = driver_choice.get().split()[0]
            try:
                self.system.assign_driver(booking.booking_id, driver_id)
            except ValueError as error:
                messagebox.showerror("Cannot assign driver", str(error))
                return
            messagebox.showinfo("Driver assigned", self.system.drivers[driver_id].name
                                + " is now assigned to booking " + booking.booking_id + ".")
            self.open_page("All Bookings")

        status_filter.bind("<<ComboboxSelected>>", refresh)
        tree.bind("<<TreeviewSelect>>", on_select)
        assign_button.configure(command=assign)
        refresh()

    def page_drivers(self):
        self.page_header("Drivers", "All drivers, and a form to add a new one")
        body = tk.Frame(self.content, bg=BG)
        body.pack(fill="both", expand=True, padx=36, pady=(0, 30))

        form = self.card(body, padx=26, pady=20)
        form.pack(side="right", fill="y", padx=(20, 0))
        self.label(form, "Add a driver", 13, True).grid(row=0, column=0, sticky="w")
        name = self.field(form, "FULL NAME", 1, width=22)
        email = self.field(form, "EMAIL", 3, width=22)
        phone = self.field(form, "PHONE", 5, width=22)
        password = self.field(form, "PASSWORD", 7, show="•", width=22)
        car_model = self.field(form, "CAR MODEL", 9, width=22)
        car_reg = self.field(form, "CAR REGISTRATION", 11, width=22)

        def add():
            try:
                driver = self.system.add_driver(name.get(), phone.get(), email.get(),
                                                password.get(), car_model.get(), car_reg.get())
            except ValueError as error:
                messagebox.showerror("Please check the details", str(error))
                return
            messagebox.showinfo("Driver added", driver.name + " was added as " + driver.user_id + ".")
            self.open_page("Drivers")

        ttk.Button(form, text="Add driver", style="Primary.TButton",
                   command=add).grid(row=13, column=0, sticky="ew", padx=(0, 14), pady=(20, 0))

        box = self.card(body)
        box.pack(side="left", fill="both", expand=True)
        tree = self.table(box, ["ID", "Name", "Email", "Phone", "Car", "Reg", "Trips"])
        for d in self.system.drivers.values():
            upcoming = len(self.system.trips_for_driver(d))
            tree.insert("", "end", values=[d.user_id, d.name, d.email, d.phone,
                                           d.car_model, d.car_reg, upcoming])

    def page_customers(self):
        self.page_header("Customers", "Everyone who has registered to book taxis")
        box = self.card(self.content)
        box.pack(fill="both", expand=True, padx=36, pady=(0, 30))
        tree = self.table(box, ["ID", "Name", "Email", "Phone", "Address", "Bookings"])
        for c in self.system.customers.values():
            count = len(self.system.bookings_for_customer(c))
            tree.insert("", "end", values=[c.user_id, c.name, c.email, c.phone, c.address, count])


def run_gui(system):
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    root = tk.Tk()
    scale = root.winfo_fpixels("1i") / 96
    setup_styles(root, scale)
    width, height = int(1180 * scale), int(740 * scale)
    x = (root.winfo_screenwidth() - width) // 2
    y = (root.winfo_screenheight() - height) // 3
    root.geometry("{}x{}+{}+{}".format(width, height, x, y))
    root.minsize(int(1050 * scale), int(680 * scale))
    TaxiApp(root, system, scale)
    root.mainloop()
