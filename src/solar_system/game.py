import arcade

from . import physics
from .bodies import create_solar_system
from .camera import OrbitCamera
from .renderer import Renderer

SUBSTEPS = 8  # physics steps per frame, smaller steps = more accurate orbits


class SolarSystemView(arcade.View):
    def __init__(self) -> None:
        super().__init__()
        self.background_color = arcade.color.BLACK
        self.bodies = create_solar_system()
        self.camera = OrbitCamera()
        self.focus = 0  # index of the body the camera follows
        self.renderer = Renderer(self.window.ctx)
        self.time = 0.0
        self.time_scale = 1.0
        self.paused = False

    def on_draw(self) -> None:
        self.clear()
        aspect = self.window.width / self.window.height
        self.renderer.draw(self.bodies, self.camera, aspect, self.time)

    def on_update(self, delta_time: float) -> None:
        self.time += delta_time
        if not self.paused:
            dt = delta_time * self.time_scale / SUBSTEPS
            for _ in range(SUBSTEPS):
                physics.step(self.bodies, dt)
        self.camera.target = self.bodies[self.focus].position

    def on_mouse_drag(
        self, x: int, y: int, dx: int, dy: int, buttons: int, modifiers: int
    ) -> None:
        self.camera.rotate(dx, dy)

    def on_mouse_scroll(self, x: int, y: int, scroll_x: float, scroll_y: float) -> None:
        self.camera.zoom(scroll_y)

    def on_key_press(self, key: int, modifiers: int) -> None:
        if key in (arcade.key.ESCAPE, arcade.key.Q):
            self.window.close()
        elif key == arcade.key.SPACE:
            self.paused = not self.paused
        elif key in (arcade.key.PLUS, arcade.key.EQUAL):
            self.time_scale *= 2.0
        elif key == arcade.key.MINUS:
            self.time_scale /= 2.0
        elif key == arcade.key.TAB:
            # Follow the next body (Shift+Tab: previous).
            step = -1 if modifiers & arcade.key.MOD_SHIFT else 1
            self.focus = (self.focus + step) % len(self.bodies)
            self.window.set_caption(f"Solar System - {self.bodies[self.focus].name}")
