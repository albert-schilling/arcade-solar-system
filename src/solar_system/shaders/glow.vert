#version 330

// Billboard: a quad that always faces the camera, centered on the sun.

uniform mat4 projection;
uniform mat4 view;
uniform vec3 center;  // world position
uniform float size;   // half-size in world units

in vec2 in_vert;  // quad corners, -1..1

out vec2 v_offset;  // distance from center, world units

void main() {
    vec4 c = view * vec4(center, 1.0);  // center in camera space
    v_offset = in_vert * size;
    c.xy += v_offset;                   // expand in camera space: faces camera
    gl_Position = projection * c;
}
