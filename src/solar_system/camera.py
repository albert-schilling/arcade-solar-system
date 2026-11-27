import math

from pyglet.math import Mat4, Vec3

ROTATE_SPEED = 0.01  # radians per pixel of mouse drag
ZOOM_STEP = 0.9  # distance factor per scroll tick
MAX_PITCH = math.radians(89)


class OrbitCamera:
    """Camera on a sphere around `target`, controlled by yaw, pitch and distance."""

    def __init__(self, distance: float = 75.0, yaw: float = 0.0, pitch: float = 0.5) -> None:
        self.target = Vec3()
        self.distance = distance
        self.yaw = yaw
        self.pitch = pitch
        self.fov = 60.0  # degrees
        self.near = 0.1
        self.far = 1000.0

    @property
    def position(self) -> Vec3:
        # Spherical to cartesian coordinates, Y is up.
        return self.target + Vec3(
            math.cos(self.pitch) * math.sin(self.yaw),
            math.sin(self.pitch),
            math.cos(self.pitch) * math.cos(self.yaw),
        ) * self.distance

    def view_matrix(self) -> Mat4:
        return Mat4.look_at(self.position, self.target, Vec3(0.0, 1.0, 0.0))

    def projection_matrix(self, aspect: float) -> Mat4:
        return Mat4.perspective_projection(aspect, self.near, self.far, self.fov)

    def rotate(self, dx: float, dy: float) -> None:
        self.yaw -= dx * ROTATE_SPEED
        self.pitch = min(max(self.pitch - dy * ROTATE_SPEED, -MAX_PITCH), MAX_PITCH)

    def zoom(self, scroll: float) -> None:
        self.distance = min(max(self.distance * ZOOM_STEP**scroll, 1.0), 500.0)
