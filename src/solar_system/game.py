from pathlib import Path

import arcade

from .sun import Sun


class SolarSystemView(arcade.View):
    def __init__(self) -> None:
        super().__init__()
        self.background_color = arcade.color.BLACK
        self.sun = Sun(self.window)

    def on_draw(self) -> None:
        self.clear()
        self.sun.on_draw()

    def on_update(self, delta_time: float) -> None:
        self.sun.on_update(delta_time)

    def on_resize(self, width: int, height: int) -> None:
        self.sun.on_resize(width, height)

    def on_key_press(self, key: int, modifiers: int) -> None:
        if key in (arcade.key.ESCAPE, arcade.key.Q):
            self.window.close()
