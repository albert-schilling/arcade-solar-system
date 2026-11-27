#version 330

#define MAX_OCCLUDERS 16  // must match MAX_OCCLUDERS in renderer.py

uniform vec3 color;
uniform vec3 sun_pos;
uniform float sun_radius;
uniform vec3 camera_pos;
uniform float emissive;  // 1.0 for the sun, 0.0 for planets

uniform vec4 occluders[MAX_OCCLUDERS];  // bodies that cast shadows: xyz = center, w = radius
uniform int num_occluders;
uniform int self_index;  // this body in occluders, skipped so it does not shadow itself

in vec3 v_world_pos;
in vec3 v_normal;

out vec4 fragColor;

const float AMBIENT = 0.04;  // keeps the night side from being pure black

// Ray cast from point p toward the sun. Returns 1.0 = fully lit, 0.0 = fully shadowed.
float sunlight(vec3 p, vec3 to_sun, float sun_dist) {
    float light = 1.0;
    for (int i = 0; i < num_occluders; i++) {
        if (i == self_index) continue;
        vec3 center = occluders[i].xyz;
        float radius = occluders[i].w;

        // Distance along the ray to the point closest to the sphere center.
        float t = dot(center - p, to_sun);
        if (t <= 0.0 || t >= sun_dist) continue;  // sphere is behind p or beyond the sun

        // How far the ray passes from the center; < radius means it hits the sphere.
        float miss = length(center - (p + to_sun * t));

        // Soft edge: the sun is a disc, not a point. Its apparent size at
        // distance t gives the width of the half shadow (penumbra).
        float penumbra = t * sun_radius / sun_dist;
        light *= smoothstep(radius - penumbra, radius + penumbra, miss);
    }
    return light;
}

void main() {
    vec3 normal = normalize(v_normal);

    if (emissive > 0.5) {
        // Sun: limb darkening, edges a bit darker than the center.
        float facing = dot(normal, normalize(camera_pos - v_world_pos));
        fragColor = vec4(color * (0.6 + 0.4 * facing), 1.0);
        return;
    }

    // Planet: diffuse (Lambert) light from the sun, blocked by other bodies.
    vec3 to_sun = sun_pos - v_world_pos;
    float sun_dist = length(to_sun);
    to_sun /= sun_dist;
    float diffuse = max(dot(normal, to_sun), 0.0);
    if (diffuse > 0.0) {
        diffuse *= sunlight(v_world_pos, to_sun, sun_dist);
    }
    fragColor = vec4(color * (AMBIENT + diffuse), 1.0);
}
