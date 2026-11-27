# Arcade

Python library for 2D games and GPU graphics, built on pyglet and OpenGL 3.3+.
Docs: https://api.arcade.academy

## Features

- Window and View structure with `on_draw` / `on_update` / input callbacks
- Sprites and sprite lists, hit boxes, collision detection
- `Camera2D` for panning and zoom
- Physics: simple built-in engines and pymunk integration
- Tiled map loading
- GUI widgets
- Shaders: `Shadertoy`, custom programs via `arcade.gl`, compute shaders
- Low-level 3D via `arcade.gl` (geometry, depth test, own matrices)

## Pros

- GPU-based, fast with many sprites
- Many game features built in
- Clean, typed, Pythonic API
- Shaders are easy to use
- Good docs with many examples

## Cons

- Smaller community than Pygame, fewer tutorials
- 2D focus

## When to use

Good for 2D games and for learning shaders in Python.
For larger 3D projects, a 3D engine (Panda3D, Ursina, Godot) does more for you.
