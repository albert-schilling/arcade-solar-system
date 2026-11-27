import arcade


class SolarSystemView(arcade.View):
    def __init__(self) -> None:
        super().__init__()
        self.background_color = arcade.color.BLACK

    def on_draw(self) -> None:
        self.clear()

    def on_update(self, delta_time: float) -> None:
        pass

    def on_key_press(self, key: int, modifiers: int) -> None:
        if key in (arcade.key.ESCAPE, arcade.key.Q):
            self.window.close()