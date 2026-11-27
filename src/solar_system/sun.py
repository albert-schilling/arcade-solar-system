from pathlib import Path

import arcade
from arcade.experimental import Shadertoy

SHADER_DIR = Path(__file__).parent / "shaders"


class Sun:
    def __init__(self, window: arcade.Window) -> None:
        self.window = window
        self.time = 0.0
        self.sun = Shadertoy(
            self.window.get_framebuffer_size(),
            (SHADER_DIR / "sun.glsl").read_text(),
        )

    def on_draw(self) -> None:
        self.sun.render(time=self.time)


    def on_update(self, delta_time: float) -> None:
        self.time += delta_time

    def on_resize(self, width: int, height: int) -> None:
        self.sun.resize(self.window.get_framebuffer_size())