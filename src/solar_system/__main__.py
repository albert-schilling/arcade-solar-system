"""
Main module for the Solar System game.
"""


import arcade

from solar_system.game import SolarSystemView

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "Solar System"

def main() -> None:
    window = arcade.Window(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
    window.show_view(SolarSystemView())
    arcade.run()

if __name__ == "__main__":
    main()