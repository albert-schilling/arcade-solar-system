// Glowing sun in the center of the screen.
// Coordinates are normalized to screen height, so the sun is round and
// independent of window size and retina scaling.

const float SUN_RADIUS = 0.08;                // in screen heights
const vec3 CORE_COLOR = vec3(1.0, 0.9, 0.6);  // pale yellow disc
const vec3 GLOW_COLOR = vec3(1.0, 0.45, 0.1); // orange halo

// Runs once per pixel; returns its color in fragColor.
void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    // Center origin, scale by height: y runs from -0.5 to 0.5.
    vec2 uv = (fragCoord - 0.5 * iResolution.xy) / iResolution.y;
    // Distance of this pixel from the sun center.
    float d = length(uv);

    // Solid disc with a soft edge.
    float core = smoothstep(SUN_RADIUS, SUN_RADIUS * 0.9, d);

    // Glow falls off with 1/d^2 and pulses slowly.
    float pulse = 1.0 + 0.05 * sin(iTime * 2.0);                       // +-5% radius
    float glow = 0.5 * pow(SUN_RADIUS * pulse / max(d, 1e-4), 2.0);   // max() avoids division by zero

    // Add disc and glow.
    vec3 color = CORE_COLOR * core + GLOW_COLOR * glow;
    color = 1.0 - exp(-color);  // tone map: keeps bright values from clipping
    fragColor = vec4(color, 1.0); // opaque
}
