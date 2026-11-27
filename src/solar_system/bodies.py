import math
from dataclasses import dataclass

from pyglet.math import Vec3

from .physics import G


@dataclass
class Body:
    name: str
    mass: float
    radius: float  # visual size only
    color: tuple[float, float, float]
    position: Vec3
    velocity: Vec3
    emissive: bool = False  # True: lights itself (the sun)


def orbiting(
    name: str,
    central: Body,
    distance: float,
    mass: float,
    radius: float,
    color: tuple[float, float, float],
    inclination: float = 0.0,
) -> Body:
    """Body on a circular orbit around `central`, tilted by `inclination` (radians)."""
    speed = math.sqrt(G * central.mass / distance)
    velocity = Vec3(0.0, math.sin(inclination), -math.cos(inclination)) * speed
    return Body(
        name,
        mass,
        radius,
        color,
        position=central.position + Vec3(distance, 0.0, 0.0),
        velocity=central.velocity + velocity,
    )


def create_solar_system() -> list[Body]:
    sun = Body("Sun", 1000.0, 2.0, (1.0, 0.85, 0.5), Vec3(), Vec3(), emissive=True)
    # Earth is heavy so its gravity can hold the moon against the sun's pull.
    # Distances are tuned for stable orbits: enough room around heavy Earth,
    # and no 2:1 period ratio between Mars and Jupiter (resonance kicks Mars out).
    earth = orbiting("Earth", sun, 14.0, 5.0, 0.35, (0.25, 0.45, 1.0))
    # Moon in Earth's orbit plane: an eclipse every half moon orbit.
    moon = orbiting("Moon", earth, 0.7, 0.05, 0.12, (0.75, 0.75, 0.7))
    bodies = [
        sun,
        orbiting("Mercury", sun, 4.5, 0.05, 0.25, (0.6, 0.6, 0.6), 0.12),
        orbiting("Venus", sun, 7.5, 0.8, 0.4, (0.9, 0.8, 0.55), 0.06),
        earth,
        moon,
        orbiting("Mars", sun, 21.0, 0.1, 0.3, (0.85, 0.35, 0.2), 0.03),
        orbiting("Jupiter", sun, 40.0, 5.0, 1.2, (0.8, 0.65, 0.5), 0.02),
    ]
    # Give the sun the opposite momentum so the system does not drift away.
    momentum = sum((b.velocity * b.mass for b in bodies[1:]), Vec3())
    sun.velocity = -momentum / sun.mass
    return bodies
