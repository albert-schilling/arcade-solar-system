# Solar System

A small 3D solar system written in Python with [arcade](https://api.arcade.academy).
The sun, five planets and a moon move under Newtonian gravity. They are drawn with
custom OpenGL shaders: diffuse lighting from the sun, ray-cast shadows with soft
edges (eclipses), and a glowing sun.

![Overview of the solar system](docs/images/overview.png)

It is a learning project about shaders, cameras and physics, not an accurate model
of our solar system. See [Limitations](#limitations).

For a short overview of the arcade library, see [ARCADE.md](ARCADE.md).

## Contents

- [Quick start](#quick-start)
  - [Controls](#controls)
- [Project structure](#project-structure)
- [Rendering](#rendering)
  - [Shaders in short](#shaders-in-short)
  - [Transform: model, view, projection](#transform-model-view-projection)
  - [Lighting](#lighting-bodyfrag)
  - [Shadows: ray casting](#shadows-ray-casting-sunlight-in-bodyfrag)
  - [Sun glow](#sun-glow-glowvert-glowfrag)
- [Physics](#physics)
  - [Gravity](#gravity-physicspy)
  - [Integration: leapfrog](#integration-leapfrog)
  - [Initial conditions](#initial-conditions-bodiespy)
  - [Stability tuning](#stability-tuning)
- [Limitations](#limitations)
  - [Scale](#scale)
  - [Physics limits](#physics-limits)
  - [Rendering limits](#rendering-limits)
- [Ideas](#ideas)

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and a GPU with OpenGL 3.3.

```sh
uv run solar-system
# or
uv run python -m solar_system
```

### Controls

| Input | Action |
| --- | --- |
| Mouse drag | Rotate the camera around the focused body |
| Scroll | Zoom |
| Tab / Shift+Tab | Follow the next / previous body |
| Space | Pause |
| `+` / `-` | Double / halve simulation speed |
| Q / Esc | Quit |

To watch an eclipse: press Tab until Earth is focused, zoom in, and look from the side.

## Project structure

```text
src/solar_system/
  __main__.py     entry point: creates the window and shows the view
  game.py         SolarSystemView: frame loop, input, physics steps
  bodies.py       Body dataclass and initial conditions
  physics.py      N-body gravity and leapfrog integrator
  camera.py       OrbitCamera: view and projection matrices
  renderer.py     uploads uniforms, draws spheres and the glow
  shaders/
    body.vert     places sphere vertices in 3D
    body.frag     lighting, shadows, sun surface
    glow.vert     camera-facing quad around the sun
    glow.frag     glow falloff and tone mapping
```

Each frame:

1. `on_update` advances physics by `delta_time * time_scale`, split into 8 substeps.
   The camera target moves to the focused body.
2. `on_draw` clears the screen. `Renderer.draw` renders every body as a sphere,
   then the sun glow on top.

## Rendering

arcade is mainly a 2D library. Its sprites and `Camera2D` are not used here.
Rendering uses `arcade.gl`, a thin wrapper around OpenGL: we create shader
programs, set uniforms, and render geometry ourselves.

### Shaders in short

Shaders are small programs in GLSL (a C-like language) that run on the GPU, in
parallel:

- The **vertex shader** runs once per vertex and decides where it lands on screen.
- The **fragment shader** runs once per pixel the shape covers and decides its color.
- **Uniforms** are values set from Python that are the same for all vertices and
  pixels: matrices, sun position, colors.

### Transform: model, view, projection

All bodies share one unit sphere mesh (`arcade.gl.geometry.sphere`). Each vertex
goes through three matrices:

```text
gl_Position = projection * view * model * vertex
```

- **model** moves and scales the unit sphere to the body (`translation @ scale`).
- **view** moves the world so the camera sits at the origin looking down -Z
  (`Mat4.look_at`).
- **projection** applies perspective: far things appear smaller
  (`Mat4.perspective_projection`, 60 degree field of view).

The camera (`camera.py`) sits on a sphere around its target. Yaw and pitch are
angles, distance is the radius. They are converted to a position with spherical
coordinates. Pitch is limited to ±89 degrees so `look_at` never looks straight
along the up vector.

Depth testing is enabled, so nearer spheres hide farther ones.

### Lighting (`body.frag`)

The sun is the only light source. Planets use **Lambert diffuse lighting**:

```glsl
vec3 to_sun = normalize(sun_pos - world_pos);
float diffuse = max(dot(normal, to_sun), 0.0);
color = base_color * (AMBIENT + diffuse);
```

The dot product of two unit vectors is the cosine of the angle between them.
A surface facing the sun gets full light (1.0). Light at a slant is spread over
more area, so the surface gets less. The terminator (day/night line) gets 0, and
the night side is clamped to 0. `AMBIENT = 0.04` keeps the night side from being
pure black, so the shape stays visible. Real space has no ambient light.

The sun is **emissive**: it skips lighting and draws its own color, slightly
darker towards the edges (*limb darkening*). This uses the angle between the surface
normal and the direction to the camera.

![Earth and moon, lit from the left](docs/images/earth-moon.png)

*Earth and moon lit by the sun from the left. The night sides are almost black.*

### Shadows: ray casting (`sunlight()` in `body.frag`)

For every lit pixel, a ray is cast from the pixel towards the sun and tested
against every other body. Python passes all bodies to the shader as
`uniform vec4 occluders[16]` (xyz = center, w = radius). `self_index` skips the
body being drawn.

For a sphere with center `c` and radius `r`, and a ray from point `p` in direction `d`:

```glsl
float t    = dot(c - p, d);           // distance along the ray to the closest point
float miss = length(c - (p + d * t)); // how far the ray passes from the center
// miss < r  ->  the ray hits the sphere  ->  shadow
```

Only spheres between the pixel and the sun count (`0 < t < sun_dist`).

**Soft shadows.** The sun is a disc, not a point. A blocker at distance `t` hides
the sun only partly near its edge, which gives a half shadow (penumbra). Its width
grows with distance:

```glsl
float penumbra = t * sun_radius / sun_dist;
light *= smoothstep(r - penumbra, r + penumbra, miss);
```

This gives a dark core (umbra) and a soft edge, as seen in solar and lunar eclipses.
It is an approximation, not an exact overlap of two discs.

| Solar eclipse | Lunar eclipse |
| --- | --- |
| ![Solar eclipse](docs/images/solar-eclipse.png) | ![Lunar eclipse](docs/images/lunar-eclipse.png) |
| The moon's shadow on Earth: dark umbra, soft penumbra. | The moon (right) inside Earth's shadow, lit only by ambient light. |

Cost: one loop over all bodies per pixel. That is cheap for a handful of bodies.
For hundreds, a shadow map or spatial structure would be needed.

### Sun glow (`glow.vert`, `glow.frag`)

The glow is drawn on a **billboard**: a quad centered on the sun. The vertex shader
expands it in camera space, so it always faces the camera. In the fragment shader:

- **Falloff:** glow strength falls off with `(radius / d)^2`, like light intensity.
  The radius pulses by ±5% over time.
- **Tone mapping:** `1 - exp(-x)` maps values from 0 to infinity smoothly into
  0 to 1. The bright center turns white instead of clipping hard.
- **Additive blending** (`BLEND_ADDITIVE`) adds the glow onto what is already
  drawn. Black adds nothing, so the quad's corners are invisible. Planets in front
  of the sun hide the glow through the depth test.

![The sun with its glow and the inner planets](docs/images/sun.png)

The glow is drawn last, with blending explicitly enabled. Without blending, the quad
would overwrite the planets behind it.

## Physics

### Gravity (`physics.py`)

Every body pulls on every other body (**N-body** simulation) with Newton's law:

```text
a_i = sum over j of  G * m_j * (r_j - r_i) / (|r_j - r_i|^2 + ε^2)^(3/2)
```

- Units are arbitrary: `G = 1`, sun mass 1000.
- Each pair is computed once and applied to both bodies with opposite signs
  (Newton's third law). The cost is O(n²) per step.
- **Softening** `ε = 0.1` avoids infinite forces when two bodies get very close.
  There are no collisions; bodies pass through each other.

### Integration: leapfrog

Positions and velocities are advanced with **leapfrog (kick-drift-kick)**:

```text
v += a(x) * dt/2     # kick
x += v * dt          # drift
v += a(x) * dt/2     # kick
```

Leapfrog is *symplectic*: energy errors stay bounded and do not grow over time.
Orbits do not slowly spiral in or out, as they do with simple Euler integration.
Each frame is split into 8 substeps for accuracy.

### Initial conditions (`bodies.py`)

Each body starts on a **circular orbit** around its parent, with speed
`v = sqrt(G * M / r)` perpendicular to the radius. `inclination` tilts the orbit
slightly out of the main plane. The moon's orbit is set relative to Earth's
position and velocity.

The sun gets the opposite of the planets' total momentum. The system's center of
mass then stays at rest instead of drifting away.

### Stability tuning

N-body systems can be chaotic. The first layout was unstable: the moon escaped and
Mars was thrown out. Two fixes:

1. **Hill sphere.** A planet can only hold a moon within roughly half its Hill
   radius `r_H = a * (m / 3M)^(1/3)`. With a light Earth the sun pulled the moon
   away. Earth's mass was raised to 5 and the moon moved close (0.7).
2. **Resonance.** Mars's orbital period was half of Jupiter's (2:1 resonance).
   Jupiter then pulled on Mars at the same point every orbit, and the pushes added
   up. The distances were changed to avoid low-integer period ratios.

The layout was checked by simulating 400 seconds without rendering. All planets
stay within 8% of their starting radius, and the moon stays between 0.59 and 0.74
from Earth.

## Limitations

This is a toy model. It looks plausible but differs from the real solar system in
almost every number.

### Scale

| Quantity | Real | Here | Why |
| --- | --- | --- | --- |
| Sun mass / Earth mass | ~333,000 | 200 | Earth must hold the moon at a visible distance |
| Sun mass / Jupiter mass | ~1,050 | 200 | tuned for stability |
| Jupiter distance / Earth distance | 5.2 | 2.9 | fits on screen |
| Sun radius / Earth distance | ~0.005 | ~0.14 | the sun would be a dot |
| Earth radius / Earth distance | ~0.00004 | 0.025 | planets would be invisible |
| Moon distance / Earth radius | ~60 | 2 | the moon would be far from Earth on screen |
| Moon orbits per year | ~13.4 | ~6.3 | follows from the masses above |
| Moon orbit tilt | 5.1° | 0° | eclipses at every new and full moon, not a few per year |

A to-scale solar system is mostly empty space. At a scale where the planets were
visible, the orbits would not fit on screen.

### Physics limits

- Only five planets and one moon. Saturn, Uranus, Neptune, other moons, dwarf
  planets and asteroids are missing.
- Orbits start circular. Real orbits are elliptical (e.g. Mercury e = 0.21,
  Mars e = 0.09). Some eccentricity appears here only from perturbations.
- Pure Newtonian gravity. No general relativity, so Mercury's extra perihelion
  precession (43″ per century) is missing.
- Bodies are point masses: no tides, no oblateness, no rotation and no axial tilt
  (no seasons, no day/night spin).
- No collisions; the softening term only hides close encounters.
- The time step follows the frame rate, so runs are not exactly reproducible. High
  time scales (`+`) make steps larger and orbits less accurate.
- The simulation uses arbitrary units, not SI or astronomical units, and no real
  ephemeris data (e.g. NASA JPL). Planet positions do not match any real date.

### Rendering limits

- Sunlight does not get weaker with distance (real intensity falls off with 1/d²).
  Every planet is lit equally brightly.
- Fake ambient light; real night sides are black apart from reflected light.
- No textures, atmospheres, clouds, rings or specular highlights. Planets are
  single-colored spheres.
- The penumbra is an approximation. There is no Earth atmosphere, so a lunar
  eclipse makes the moon dark grey instead of the real red.
- At most 16 bodies can cast shadows (`MAX_OCCLUDERS`).
- No starfield background.
- Shader values are 32-bit floats. That is fine here, but would cause jitter at real
  solar-system distances.

## Ideas

- Orbit trails
- Starfield background
- Planet textures and rotation, axial tilt
- Real data and units (astronomical units, years) with a logarithmic display scale
- Moon orbit tilted 5° for realistic eclipse seasons
- Collisions and merging
- Physics in numpy or a compute shader for many bodies
