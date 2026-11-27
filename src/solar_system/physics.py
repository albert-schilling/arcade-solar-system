from __future__ import annotations

from typing import TYPE_CHECKING

from pyglet.math import Vec3

if TYPE_CHECKING:
    from .bodies import Body

G = 1.0  # gravitational constant in simulation units
SOFTENING = 0.1  # avoids infinite force when two bodies get very close


def accelerations(bodies: list[Body]) -> list[Vec3]:
    """Newtonian gravity: every body pulls on every other body."""
    acc = [Vec3() for _ in bodies]
    for i, a in enumerate(bodies):
        for j in range(i + 1, len(bodies)):
            b = bodies[j]
            delta = b.position - a.position
            dist_sq = delta.dot(delta) + SOFTENING**2
            force_dir = delta / (dist_sq * dist_sq**0.5)  # delta / |delta|^3
            acc[i] += force_dir * (G * b.mass)
            acc[j] -= force_dir * (G * a.mass)
    return acc


def step(bodies: list[Body], dt: float) -> None:
    """Advance one time step with leapfrog (kick-drift-kick): stable orbits."""
    for body, a in zip(bodies, accelerations(bodies)):
        body.velocity += a * (dt / 2)
    for body in bodies:
        body.position += body.velocity * dt
    for body, a in zip(bodies, accelerations(bodies)):
        body.velocity += a * (dt / 2)
