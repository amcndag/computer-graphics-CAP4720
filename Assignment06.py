# Assignment 6
# render a teapot object with its bounding box
#   - press P to start rotation
#   - press B to toggle between blending and outline drawing
#   - press E to toggle between line mode and fill mode of teapot
# uses the pillow library
# to use, please also download: 1) helpers.py 2) checker.jpg 3) utah_teapot.obj

import glfw
import moderngl
import numpy
from PIL import Image
from pyglm import glm
import time

## New packages imported
from pywavefront import Wavefront as loadObj # To read .obj file
from helpers import get_unit_cube, get_obj_scene_bounds

# glm.lookat(eye, lookAtPosition, up)
M = glm.lookAt(glm.vec3(0, 2, 2), glm.vec3(0, 0, 0), glm.vec3(0, 1, 0))
print(M)
# coordinate transformation mat:
# [x_U][y_U][z_U][-U*e]
# [x_V][y_V][z_V][-V*e]
# [x_W][y_W][z_W][-W*e]
# [0][0][0][1]
# multiplied by the eye vector is the vec3(0, 0, 0) because the eye point in the new coordinate frame, will get this because it is the origin point
# when you multiply each individual row by the transformation mat, it becomes the respective axes (U row is 1,0,0; etc)

fov = 90
aspect = 1.25
near = 1
far = 5
M1 = glm.perspective(glm.radians(fov), aspect, near, far)
print(M1) #projectionMatrix

glfw.init()

window = glfw.create_window(1280, 720, "Assignment 6: Amanda Go", None, None)
if not window:
    print("Failed to create GLFW window")
    glfw.terminate()
else:
    glfw.make_context_current(window)
    ctx = moderngl.create_context()
    if not ctx:
        print("ModernGL could not create hook onto the current context")
        glfw.destroy_window(window)
        glfw.terminate()
    else:
        width, height = glfw.get_framebuffer_size(window)
        ctx.viewport = (0, 0, width, height)
        ctx.enable(moderngl.DEPTH_TEST)

pause = True
fov_y=45
blend_flag = False
edge_flag = False
#1. Keyinput callback
def key_callback(window, key, scancode, action, mods):
    global pause, fov_y, blend_flag, edge_flag
    if action == glfw.PRESS or action == glfw.REPEAT:
        if key == glfw.KEY_ESCAPE:
          glfw.set_window_should_close(window, True)
        elif key == glfw.KEY_P:
          pause = not pause
        elif key == glfw.KEY_B:
          blend_flag = not blend_flag
        elif key == glfw.KEY_E:
          edge_flag = not edge_flag
        elif key == glfw.KEY_UP:
            fov_y = fov_y + 1
        elif key == glfw.KEY_DOWN:
            fov_y = fov_y - 1

glfw.set_key_callback(window, key_callback)

#2. Window resize callback
def framebuffer_size_callback(window, w, h):
    global width, height
    # 1. Update the ModernGL viewport size
    ctx.viewport = (0, 0, w, h)
    # 2. Avoid division by zero if window is minimized
    if h == 0:
        h = 1
    if w == 0:
        w = 1
    width = w
    height = h
    
glfw.set_framebuffer_size_callback(window, framebuffer_size_callback)

filename = "checker.jpg"
img = Image.open(filename).convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM)
texture = ctx.texture(img.size, components=4, data=img.tobytes())
texture.build_mipmaps()
texture.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)

dummy_texture = ctx.texture(size=(1, 1), components=4, data=b'\xff\xff\xff\x80')

# vertex shader
vShader_code = '''
#version 330 core
in vec3 position;
in vec3 normal;
in vec2 texCoords;
 
uniform mat4 P, V, M;
 
out vec2 uv;
out vec3 N;
 
void main(){
    uv = texCoords;
    mat3 normal_matrix = mat3(transpose(inverse(M)));
    N = normalize(normal_matrix*normal);
    gl_Position = P*V*M*vec4(position, 1);
}
'''

fShader_code = '''
#version 330 core
uniform sampler2D texID;
in vec2 uv;
in vec3 N;

out vec4 out_color;
void main(){
    vec3 normal = normalize(N);
    vec4 color_and_alpha = texture(texID, uv);
    vec3 color = color_and_alpha.rgb;
    float alpha = color_and_alpha.a;
    out_color = vec4(color*(normal+1)/2.,alpha);
}
'''
shader_program = ctx.program(vertex_shader = vShader_code, fragment_shader = fShader_code)

scene= loadObj("utah_teapot.obj")
vaos = []
for name, material in scene.materials.items():
    print(material.vertex_format)
    vbo = ctx.buffer(numpy.array(material.vertices, dtype='f4'))
    vao = ctx.vertex_array(
        shader_program, [(vbo, "2f 3f 3f", "texCoords", "normal", "position")]
    )
    vaos.append(vao)

aabb = get_obj_scene_bounds(scene)

positions, normals, texCoords, faces = get_unit_cube()
cube_vbo = ctx.buffer(numpy.hstack((positions, normals, texCoords), dtype="f4"))

cube_face_ibo = ctx.buffer(faces)
cube_face_vao = ctx.vertex_array(
    shader_program,
    [(cube_vbo, '3f 3f 2f', 'position', 'normal', 'texCoords')],
    index_buffer = cube_face_ibo
)

edges = []
for i in range(0, len(positions),4):
    # Form 3 explicit edge pairs, sorting each to avoid duplicates like (1,2) and (2,1)
    edges.append([i, i+1])
    edges.append([i+1, i+2])
    edges.append([i+2, i+3])
    edges.append([i+3, i])

cube_edge_ibo = ctx.buffer(numpy.array(edges, dtype="i4"))
cube_edge_vao = ctx.vertex_array(
    shader_program,
    [(cube_vbo, '3f 3f 2f', 'position', 'normal', 'texCoords')],
    index_buffer = cube_edge_ibo
)

def create_P_Matrix():
    # return matrix
    dia= aabb["dia"]
    far= 10 * dia
    near= 0.1 * dia
    aspect= width/height
    return glm.perspective(glm.radians(fov_y),aspect,near,far)
def create_V_Matrix(camera_axis):
    #return matrix
    center=aabb["center"]
    eye= center + 2*aabb["dia"]*camera_axis
    up= glm.vec3(0,1,0)
    return glm.lookAt(eye, center, up)

def render_teapot():
    shader_program["texID"].value = 0
    M_matrix = glm.mat4(1)

    # teapot rendering:
    texture.use(0)
    shader_program["M"].write(M_matrix)
    if edge_flag:
        ctx.wireframe = True
    for vao in vaos:
        vao.render(moderngl.TRIANGLES)
    if edge_flag:
        ctx.wireframe = False

    # bounding box rendering:
    scale = glm.scale(glm.mat4(1), glm.vec3(aabb["size"]))
    translate = glm.translate(glm.mat4(1), glm.vec3(aabb["center"]))
    M_matrix = translate * scale
    shader_program["M"].write(M_matrix)
    dummy_texture.use(0)
    if blend_flag:
        ctx.enable(moderngl.BLEND)
        cube_face_vao.render(moderngl.TRIANGLES)
        ctx.disable(moderngl.BLEND)
    else:
        cube_edge_vao.render(moderngl.LINES)

# Add code for Main Camera axis.

FPS = 30
RENDER_INTERVAL = 1/FPS
last_render_time = 0.0
angle_in_degrees = 0

# Main render loop
while not glfw.window_should_close(window):
    glfw.wait_events_timeout(RENDER_INTERVAL) # glfw.poll_events()
    current_time = time.perf_counter()
    if current_time - last_render_time >= RENDER_INTERVAL:
        last_render_time = current_time
        
        ctx.clear(0.2, 0.2, 0.2)
        # Compute rotation matrix for the camera axis
        aspect_ratio = width/height

        x_rotate = glm.rotate(glm.mat4(1), glm.radians(-25), glm.vec3(1,0,0))
        y_rotate= glm.rotate(glm.mat4(1), glm.radians(angle_in_degrees), glm.vec3(0,1,0))
        camera_axis= glm.mat3(y_rotate*x_rotate)*glm.vec3(0, 0, 1)
        V_matrix=create_V_Matrix(camera_axis)
        P_matrix=create_P_Matrix()

        shader_program["V"].write(V_matrix)
        shader_program["P"].write(P_matrix)

        render_teapot()

        glfw.swap_buffers(window)
        if not pause:
            angle_in_degrees = angle_in_degrees+1
            if angle_in_degrees >= 360:
                angle_in_degrees = angle_in_degrees-360

# Terminate GLFW safely
glfw.terminate()