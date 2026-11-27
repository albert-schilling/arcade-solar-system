#version 330

uniform mat4 projection;
uniform mat4 view;
uniform mat4 model;  // translation + uniform scale only

in vec3 in_position;
in vec3 in_normal;

out vec3 v_world_pos;
out vec3 v_normal;

void main() {
    vec4 world = model * vec4(in_position, 1.0);
    v_world_pos = world.xyz;
    v_normal = in_normal;  // no rotation in model, so normals stay valid
    gl_Position = projection * view * world;
}
