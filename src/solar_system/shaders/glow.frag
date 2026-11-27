#version 330

uniform float radius;  // sun radius, world units
uniform float size;    // quad half-size, world units
uniform vec3 color;
uniform float time;

in vec2 v_offset;

out vec4 fragColor;

void main() {
    float d = length(v_offset);

    // Glow falls off with 1/d^2 and pulses slowly.
    float pulse = 1.0 + 0.05 * sin(time * 2.0);              // +-5% radius
    float glow = 0.5 * pow(radius * pulse / max(d, 1e-3), 2.0);
    glow *= 1.0 - smoothstep(0.5 * size, size, d);           // fade out before quad edge

    // Tone map; blending is additive, so black adds nothing.
    fragColor = vec4(1.0 - exp(-color * glow), 1.0);
}
