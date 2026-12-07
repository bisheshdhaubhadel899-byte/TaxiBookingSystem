"""
draw_diagrams.py - draws the three UML diagrams as PNG images using Pillow.

    python diagrams/source/draw_diagrams.py

Creates: diagrams/use_case_diagram.png, diagrams/activity_diagram.png,
         diagrams/class_diagram.png
(The .puml files in this folder contain the same diagrams in PlantUML text,
 which can be pasted into https://www.plantuml.com/plantuml to edit them.)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = (30, 34, 53)
GREY = (107, 114, 128)
YELLOW_FILL = (255, 243, 205)
BLUE_FILL = (232, 238, 252)
GREEN_FILL = (229, 247, 236)
HEADER_FILL = (255, 197, 49)
WHITE = (255, 255, 255)


def font(size, bold=False, italic=False):
    names = ["segoeuib.ttf" if bold else ("segoeuii.ttf" if italic else "segoeui.ttf"),
             "arialbd.ttf" if bold else "arial.ttf", "DejaVuSans.ttf"]
    for name in names:
        for folder in ["C:/Windows/Fonts", ""]:
            try:
                return ImageFont.truetype(os.path.join(folder, name) if folder else name, size)
            except OSError:
                pass
    return ImageFont.load_default()


F = font(24)
F_SMALL = font(20)
F_BOLD = font(26, bold=True)
F_TITLE = font(40, bold=True)
F_ITALIC = font(20, italic=True)


def text_centre(d, xy, text, f=F, fill=INK):
    lines = text.split("\n")
    heights = [d.textbbox((0, 0), line, font=f)[3] for line in lines]
    line_h = max(heights) + 6
    y = xy[1] - line_h * len(lines) / 2
    for line in lines:
        w = d.textlength(line, font=f)
        d.text((xy[0] - w / 2, y), line, font=f, fill=fill)
        y += line_h


def arrow_head(d, start, end, size=18, style="filled"):
    """Draw an arrow head at 'end' pointing away from 'start'."""
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    left = (end[0] - size * math.cos(angle - 0.4), end[1] - size * math.sin(angle - 0.4))
    right = (end[0] - size * math.cos(angle + 0.4), end[1] - size * math.sin(angle + 0.4))
    if style == "filled":
        d.polygon([end, left, right], fill=INK)
    elif style == "open":
        d.line([left, end, right], fill=INK, width=3)
    elif style == "triangle":   # inheritance (hollow triangle)
        left = (end[0] - 26 * math.cos(angle - 0.45), end[1] - 26 * math.sin(angle - 0.45))
        right = (end[0] - 26 * math.cos(angle + 0.45), end[1] - 26 * math.sin(angle + 0.45))
        d.polygon([end, left, right], fill=WHITE, outline=INK, width=3)
    elif style == "diamond":    # composition (filled diamond)
        back = (end[0] - 34 * math.cos(angle), end[1] - 34 * math.sin(angle))
        left = (end[0] - 17 * math.cos(angle - 0.5), end[1] - 17 * math.sin(angle - 0.5))
        right = (end[0] - 17 * math.cos(angle + 0.5), end[1] - 17 * math.sin(angle + 0.5))
        d.polygon([end, left, back, right], fill=INK)


def dashed_line(d, a, b, dash=14, gap=10, width=3):
    length = math.dist(a, b)
    steps = int(length // (dash + gap)) + 1
    for i in range(steps):
        s = i * (dash + gap) / length
        e = min((i * (dash + gap) + dash) / length, 1)
        if s >= 1:
            break
        d.line([(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s),
                (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e)], fill=INK, width=width)


def path(d, points, head="filled", width=3):
    d.line(points, fill=INK, width=width, joint="curve")
    if head:
        arrow_head(d, points[-2], points[-1], style=head)


# ==========================================================================
# 1. Use case diagram
# ==========================================================================
def stick_figure(d, x, y, name):
    d.ellipse([x - 24, y - 110, x + 24, y - 62], outline=INK, width=4)
    d.line([x, y - 62, x, y], fill=INK, width=4)
    d.line([x - 44, y - 40, x + 44, y - 40], fill=INK, width=4)
    d.line([x, y, x - 34, y + 56], fill=INK, width=4)
    d.line([x, y, x + 34, y + 56], fill=INK, width=4)
    text_centre(d, (x, y + 88), name, F_BOLD)


def use_case_diagram():
    img = Image.new("RGB", (2000, 1400), WHITE)
    d = ImageDraw.Draw(img)
    text_centre(d, (1000, 50), "Use Case Diagram - Taxi Booking System", F_TITLE)

    d.rounded_rectangle([430, 110, 1570, 1360], 24, outline=INK, width=4, fill=(250, 251, 253))
    text_centre(d, (1000, 150), "CityCab Taxi Booking System", F_BOLD)

    cases = {
        "register": ((700, 250), "Register account"),
        "book": ((700, 380), "Book a taxi"),
        "view": ((700, 510), "View my bookings"),
        "update": ((700, 640), "Update booking"),
        "cancel": ((700, 770), "Cancel booking"),
        "trips": ((700, 1230), "View assigned trips"),
        "login": ((700, 960), "Log in"),
        "all": ((1300, 300), "View all bookings"),
        "assign": ((1300, 440), "Assign driver\nto booking"),
        "check": ((1300, 620), "Check driver is free\n(no overlap)"),
        "adddriver": ((1300, 1000), "Add driver"),
        "customers": ((1300, 1180), "View customers"),
    }
    sizes = {"check": (290, 110), "assign": (270, 100)}

    actors = {"Customer": (200, 520), "Driver": (200, 1150), "Administrator": (1800, 720)}
    links = {
        "Customer": ["register", "book", "view", "update", "cancel", "login"],
        "Driver": ["trips", "login"],
        "Administrator": ["all", "assign", "adddriver", "customers", "login"],
    }
    for actor, keys in links.items():
        ax, ay = actors[actor]
        for key in keys:
            (cx, cy), _ = cases[key]
            w = sizes.get(key, (270, 90))[0]
            start = (ax + (60 if ax < cx else -60), ay - 40)
            end = (cx - w / 2 if ax < cx else cx + w / 2, cy)
            d.line([start, end], fill=INK, width=3)

    # <<include>> relationships (dashed arrows)
    dashed_line(d, (1300, 490), (1300, 563))
    arrow_head(d, (1300, 490), (1300, 565), style="open")
    d.text((1315, 510), "«include»", font=F_ITALIC, fill=GREY)

    for key, ((cx, cy), label) in cases.items():
        w, h = sizes.get(key, (270, 90))
        fill = GREEN_FILL if key == "check" else YELLOW_FILL
        d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=fill, outline=INK, width=3)
        text_centre(d, (cx, cy), label, F_SMALL if "\n" in label else F)

    for name, (x, y) in actors.items():
        stick_figure(d, x, y, name)

    img.save(os.path.join(OUT, "use_case_diagram.png"))


# ==========================================================================
# 2. Activity diagram (customer books a taxi)
# ==========================================================================
def box(d, cx, cy, text, w=340, h=80, fill=BLUE_FILL):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26,
                        fill=fill, outline=INK, width=3)
    text_centre(d, (cx, cy), text, F_SMALL)


def diamond(d, cx, cy, text, w=300, h=120):
    d.polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)],
              fill=YELLOW_FILL, outline=INK, width=3)
    text_centre(d, (cx, cy), text, F_SMALL)


def activity_diagram():
    img = Image.new("RGB", (1500, 1500), WHITE)
    d = ImageDraw.Draw(img)
    text_centre(d, (750, 45), "Activity Diagram - Customer Books a Taxi", F_TITLE)

    # Swimlanes
    d.rectangle([40, 100, 1460, 1470], outline=INK, width=3)
    d.line([750, 100, 750, 1470], fill=INK, width=3)
    d.rectangle([40, 100, 1460, 160], outline=INK, width=3, fill=(240, 241, 246))
    text_centre(d, (395, 130), "Customer", F_BOLD)
    text_centre(d, (1105, 130), "Taxi Booking System", F_BOLD)

    C, S = 395, 1105     # x centre of each lane

    d.ellipse([C - 22, 200, C + 22, 244], fill=INK)                         # start
    path(d, [(C, 244), (C, 300)])
    box(d, C, 340, "Enter email and password")
    path(d, [(C + 170, 340), (S - 150, 340)])
    diamond(d, S, 340, "Login details\ncorrect?")
    path(d, [(S, 280), (S, 250), (C + 120, 250), (C + 120, 300)])            # no -> try again
    d.text((S - 230, 212), "[no] show error", font=F_ITALIC, fill=GREY)
    path(d, [(S, 400), (S, 470)])
    d.text((S + 12, 412), "[yes]", font=F_ITALIC, fill=GREY)
    box(d, S, 510, "Show customer dashboard")
    path(d, [(S - 170, 510), (C + 180, 510)])
    box(d, C, 510, "Open 'Book a Trip' and enter\npickup, drop-off, date, time", w=360, h=96)
    path(d, [(C, 558), (C, 650)])
    box(d, C, 690, "Click 'Book taxi'")
    path(d, [(C + 170, 690), (S - 150, 690)])
    diamond(d, S, 690, "Details valid?\n(filled in, different,\nin the future)", w=330, h=150)
    path(d, [(S + 165, 690), (1400, 690), (1400, 600), (C + 120, 600), (C + 120, 558)])  # no
    d.text((S + 30, 560), "[no] show error message", font=F_ITALIC, fill=GREY)
    path(d, [(S, 765), (S, 830)])
    d.text((S + 12, 778), "[yes]", font=F_ITALIC, fill=GREY)
    box(d, S, 870, "Create booking\n(status = Pending)", h=90)
    path(d, [(S, 915), (S, 990)])
    box(d, S, 1030, "Save booking to\nbookings.json", h=90, fill=GREEN_FILL)
    path(d, [(S, 1075), (S, 1150)])
    box(d, S, 1190, "Show confirmation\nwith booking ID", h=90)
    path(d, [(S - 170, 1190), (C + 170, 1190)])
    box(d, C, 1190, "See booking in\n'My Bookings' (Pending)", h=90)
    path(d, [(C, 1235), (C, 1330)])
    d.ellipse([C - 30, 1330, C + 30, 1390], outline=INK, width=4)            # end
    d.ellipse([C - 18, 1342, C + 18, 1378], fill=INK)

    img.save(os.path.join(OUT, "activity_diagram.png"))


# ==========================================================================
# 3. Class diagram
# ==========================================================================
def uml_class(d, x, y, w, name, attributes, methods, stereotype=None, fill=BLUE_FILL):
    """Draw a class box. Returns (x, y, w, h)."""
    row = 30
    head_h = 70 if stereotype else 52
    h = head_h + max(len(attributes), 1) * row + 16 + max(len(methods), 1) * row + 16
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=INK, width=3)
    d.rectangle([x, y, x + w, y + head_h], fill=fill, outline=INK, width=3)
    if stereotype:
        text_centre(d, (x + w / 2, y + 20), stereotype, F_ITALIC, GREY)
        text_centre(d, (x + w / 2, y + 48), name, F_BOLD)
    else:
        text_centre(d, (x + w / 2, y + head_h / 2), name, F_BOLD)
    ty = y + head_h + 8
    for a in attributes:
        d.text((x + 14, ty), a, font=F_SMALL, fill=INK)
        ty += row
    ty = y + head_h + max(len(attributes), 1) * row + 16
    d.line([x, ty, x + w, ty], fill=INK, width=3)
    ty += 8
    for m in methods:
        d.text((x + 14, ty), m, font=F_SMALL, fill=INK)
        ty += row
    return x, y, w, h


def class_diagram():
    img = Image.new("RGB", (2200, 1900), WHITE)
    d = ImageDraw.Draw(img)
    text_centre(d, (1100, 45), "Class Diagram - Taxi Booking System", F_TITLE)

    app = uml_class(d, 50, 110, 460, "TaxiApp", ["- root : Tk", "- system : TaxiSystem",
                                                 "- user : User"],
                    ["+ show_login()", "+ show_register()", "+ show_dashboard()",
                     "+ open_page(name)", "+ page_book_trip(booking)", "+ page_my_bookings()",
                     "+ page_all_bookings()", "+ page_drivers()"], "«GUI - gui.py»")
    menu = uml_class(d, 50, 690, 460, "text_menu", [],
                     ["+ run_text_menu(system)", "+ customer_menu(system, customer)",
                      "+ driver_menu(system, driver)", "+ admin_menu(system, admin)"],
                     "«module - text_menu.py»")
    system = uml_class(d, 640, 110, 600, "TaxiSystem",
                       ["- storage : Storage", "- customers : dict[str, Customer]",
                        "- drivers : dict[str, Driver]", "- admins : dict[str, Admin]",
                        "- bookings : dict[str, Booking]"],
                       ["+ load()", "+ save()", "+ login(email, password) : User",
                        "+ register_customer(name, address, phone, email, pw)",
                        "+ add_driver(name, phone, email, pw, car_model, car_reg)",
                        "+ book_trip(customer, pickup, dropoff, date, time)",
                        "+ update_booking(customer, booking_id, ...)",
                        "+ cancel_booking(customer, booking_id)",
                        "+ bookings_for_customer(customer) : list",
                        "+ trips_for_driver(driver) : list", "+ all_bookings() : list",
                        "+ find_clash(driver_id, booking) : Booking",
                        "+ free_drivers(booking) : list",
                        "+ assign_driver(booking_id, driver_id)"], fill=HEADER_FILL)
    storage = uml_class(d, 1420, 110, 400, "Storage", ["- folder : str"],
                        ["+ load(filename, default)", "+ save(filename, data)",
                         "+ exists(filename) : bool"])
    booking = uml_class(d, 1420, 520, 420, "Booking",
                        ["- booking_id : str", "- customer_id : str", "- pickup : str",
                         "- dropoff : str", "- date : str", "- time : str",
                         "- status : str", "- driver_id : str"],
                        ["+ start() : datetime", "+ end() : datetime",
                         "+ overlaps(other) : bool", "+ is_active() : bool",
                         "+ is_upcoming() : bool", "+ to_dict() / from_dict()"])
    user = uml_class(d, 700, 900, 480, "User",
                     ["- user_id : str", "- name : str", "- email : str", "- phone : str",
                      "- password_hash : str"],
                     ["+ check_password(password) : bool", "+ to_dict() : dict",
                      "+ from_dict(data) : User"], "«parent class»")
    customer = uml_class(d, 250, 1470, 400, "Customer", ["- address : str"], ["+ to_dict() : dict"])
    driver = uml_class(d, 740, 1470, 400, "Driver", ["- car_model : str", "- car_reg : str"],
                       ["+ to_dict() : dict"])
    admin = uml_class(d, 1230, 1470, 400, "Admin", [], [])

    def bottom(c, dx=0.5):
        return (c[0] + c[2] * dx, c[1] + c[3])

    def top(c, dx=0.5):
        return (c[0] + c[2] * dx, c[1])

    def left(c, dy=0.5):
        return (c[0], c[1] + c[3] * dy)

    def right(c, dy=0.5):
        return (c[0] + c[2], c[1] + c[3] * dy)

    # Inheritance: Customer, Driver, Admin -> User
    join_y = 1400
    for child in (customer, driver, admin):
        d.line([top(child), (top(child)[0], join_y)], fill=INK, width=3)
    d.line([(top(customer)[0], join_y), (top(admin)[0], join_y)], fill=INK, width=3)
    d.line([(940, join_y), bottom(user)], fill=INK, width=3)
    arrow_head(d, (940, join_y), bottom(user), style="triangle")
    d.text((955, join_y - 70), "inheritance", font=F_ITALIC, fill=GREY)

    # Composition: TaxiSystem owns Users, Bookings and a Storage object
    d.line([bottom(system, 0.5), top(user)], fill=INK, width=3)
    arrow_head(d, top(user), bottom(system, 0.5), style="diamond")
    d.text((950, bottom(system)[1] + 30), "1", font=F_SMALL, fill=INK)
    d.text((950, top(user)[1] - 36), "0..*", font=F_SMALL, fill=INK)

    d.line([right(system, 0.13), left(storage, 0.5)], fill=INK, width=3)
    arrow_head(d, left(storage, 0.5), right(system, 0.13), style="diamond")
    d.text((1260, right(system, 0.13)[1] - 34), "1", font=F_SMALL, fill=INK)
    d.text((1385, left(storage)[1] - 34), "1", font=F_SMALL, fill=INK)

    d.line([right(system, 0.62), left(booking, 0.3)], fill=INK, width=3)
    arrow_head(d, left(booking, 0.3), right(system, 0.62), style="diamond")
    d.text((1252, right(system, 0.62)[1] + 22), "1", font=F_SMALL, fill=INK)
    d.text((1360, left(booking, 0.3)[1] - 34), "0..*", font=F_SMALL, fill=INK)

    # Associations: Customer makes Bookings, Driver is assigned Bookings
    cust_x, drv_x = bottom(booking, 0.85)[0], bottom(booking, 0.55)[0]
    by = bottom(booking)[1]
    path(d, [bottom(customer), (bottom(customer)[0], 1860), (cust_x, 1860), (cust_x, by)], head=None)
    path(d, [bottom(driver), (bottom(driver)[0], 1800), (drv_x, 1800), (drv_x, by)], head=None)
    d.text((bottom(customer)[0] + 12, bottom(customer)[1] + 8), "1", font=F_SMALL, fill=INK)
    d.text((bottom(driver)[0] + 12, bottom(driver)[1] + 8), "0..1", font=F_SMALL, fill=INK)
    d.text((1100, 1822), "makes", font=F_ITALIC, fill=GREY)
    d.text((1100, 1762), "is assigned to", font=F_ITALIC, fill=GREY)
    d.text((cust_x + 10, by + 8), "0..*", font=F_SMALL, fill=INK)
    d.text((drv_x + 10, by + 8), "0..*", font=F_SMALL, fill=INK)

    # Dependencies: GUI and text menu use TaxiSystem
    dashed_line(d, right(app, 0.3), left(system, 0.3 * app[3] / system[3] + 0.0))
    arrow_head(d, right(app, 0.3), left(system, 0.3 * app[3] / system[3]), style="open")
    d.text((535, right(app, 0.3)[1] - 34), "«uses»", font=F_ITALIC, fill=GREY)
    end = (left(system)[0], 640)
    dashed_line(d, right(menu, 0.4), end)
    arrow_head(d, right(menu, 0.4), end, style="open")
    d.text((535, right(menu, 0.4)[1] - 50), "«uses»", font=F_ITALIC, fill=GREY)

    img.save(os.path.join(OUT, "class_diagram.png"))


if __name__ == "__main__":
    use_case_diagram()
    activity_diagram()
    class_diagram()
    print("Diagrams saved to", OUT)
