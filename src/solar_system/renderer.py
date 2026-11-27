from pathlib import Path

import arcade
from arcade.gl import geometry
from pyglet.math import Mat4, Vec3

from .bodies import Body
from .camera import OrbitCamera

SHADER_DIR = Path(__file__).parent / "shaders"
GLOW_SIZE = 10.0  # glow quad half-size, in sun radii
MAX_OCCLUDERS = 16  # must match the array size in body.frag


def load_program(ctx: arcade.ArcadeContext, name: str) -> arcade.gl.Program:
    return ctx.program(
        vertex_shader=(SHADER_DIR / f"{name}.vert").read_text(),
        fragment_shader=(SHADER_DIR / f"{name}.frag").read_text(),
    )


class Renderer:
    """Draws bodies as lit spheres and the sun's glow as a camera-facing quad."""

    def __init__(self, ctx: arcade.ArcadeContext) -> None:
        self.ctx = ctx
        self.sphere = geometry.sphere(1.0, 48, 24, uvs=False)  # unit sphere, scaled per body
        self.quad = geometry.quad_2d(size=(2.0, 2.0))  # corners at -1..1
        self.body_program = load_program(ctx, "body")
        self.glow_program = load_program(ctx, "glow")

    def draw(self, bodies: list[Body], camera: OrbitCamera, aspect: float, time: float) -> None:
        view = camera.view_matrix()
        projection = camera.projection_matrix(aspect)
        sun = next(b for b in bodies if b.emissive)

        with self.ctx.enabled(self.ctx.DEPTH_TEST, self.ctx.BLEND):
            p = self.body_program
            p["projection"] = projection
            p["view"] = view
            p["sun_pos"] = sun.position
            p["sun_radius"] = sun.radius
            p["camera_pos"] = camera.position

            # Every non-emitting body can cast a shadow: send (x, y, z, radius) for each.
            occluders = [b for b in bodies if not b.emissive][:MAX_OCCLUDERS]
            data = [v for b in occluders for v in (*b.position, b.radius)]
            p["occluders"] = data + [0.0] * (4 * MAX_OCCLUDERS - len(data))
            p["num_occluders"] = len(occluders)

            for body in bodies:
                p["model"] = Mat4.from_translation(body.position) @ Mat4.from_scale(
                    Vec3(body.radius, body.radius, body.radius)
                )
                p["color"] = body.color
                p["emissive"] = 1.0 if body.emissive else 0.0
                p["self_index"] = occluders.index(body) if body in occluders else -1
                self.sphere.render(p)

            # Glow last, added on top of what is already drawn.
            g = self.glow_program
            g["projection"] = projection
            g["view"] = view
            g["center"] = sun.position
            g["size"] = sun.radius * GLOW_SIZE
            g["radius"] = sun.radius
            g["color"] = (1.0, 0.45, 0.1)
            g["time"] = time
            self.ctx.blend_func = self.ctx.BLEND_ADDITIVE
            self.quad.render(g)
            self.ctx.blend_func = self.ctx.BLEND_DEFAULT
