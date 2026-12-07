import sys

from taxi_system import TaxiSystem


def main():
    system = TaxiSystem()

    if "--text" in sys.argv:
        from text_menu import run_text_menu
        run_text_menu(system)
    else:
        from gui import run_gui
        run_gui(system)

    system.save()


if __name__ == "__main__":
    main()
