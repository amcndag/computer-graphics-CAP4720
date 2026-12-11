# Assignment 4
# create a cube with a rendered image 
#   - press P to start rotation
# uses the pillow library

import glfw
import moderngl
import numpy
import time
from PIL import Image

# Add any other required package below
from pyglm import glm

glfw.init()

window = glfw.create_window(1280, 720, "Assignment 4: Amanda Go", None, None)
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

pauseFlag = True

#1. Keyinput callback
def key_callback(window, key, scancode, action, mods):
    global pauseFlag
    if action == glfw.PRESS:
        if key == glfw.KEY_ESCAPE:
            glfw.set_window_should_close(window, True)
        elif key == glfw.KEY_P:
            pauseFlag = not pauseFlag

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

filename = "IotaPhiTheta.png"
img = Image.open(filename).convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM)
texture = ctx.texture(img.size, components=4, data=img.tobytes())
texture.build_mipmaps()
texture.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
texture.repeat_x = True
texture.repeat_y = True

# 24 unique vertices, each with 3 spatial coordinates [X, Y, Z]
cubePositions = numpy.array([
    # Front Face (Z = 0.5)
    [-0.5, -0.5,  0.5], [ 0.5, -0.5,  0.5], [ 0.5,  0.5,  0.5], [-0.5,  0.5,  0.5],
    # Back Face (Z = -0.5)
    [ 0.5, -0.5, -0.5], [-0.5, -0.5, -0.5], [-0.5,  0.5, -0.5], [ 0.5,  0.5, -0.5],
    # Left Face (X = -0.5)
    [-0.5, -0.5, -0.5], [-0.5, -0.5,  0.5], [-0.5,  0.5,  0.5], [-0.5,  0.5, -0.5],
    # Right Face (X = 0.5)
    [ 0.5, -0.5,  0.5], [ 0.5, -0.5, -0.5], [ 0.5,  0.5, -0.5], [ 0.5,  0.5,  0.5],
    # Top Face (Y = 0.5)
    [-0.5,  0.5,  0.5], [ 0.5,  0.5,  0.5], [ 0.5,  0.5, -0.5], [-0.5,  0.5, -0.5],
    # Bottom Face (Y = -0.5)
    [-0.5, -0.5, -0.5], [ 0.5, -0.5, -0.5], [ 0.5, -0.5,  0.5], [-0.5, -0.5,  0.5]
],dtype="f4")

# 24 unique mapping coordinates, each with 2 mapping components [U, V]

cubeTexCoords = numpy.array([
    # Front Face
    [0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0],
    # Back Face
    [0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0],
    # Left Face
    [0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0],
    # Right Face
    [0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0],
    # Top Face
    [0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0],
    # Bottom Face
    [0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]
],dtype="f4")


# 24 unique lighting normals, each with 3 vector coordinates [X, Y, Z]
cubeNormals = numpy.array([
    # Front Face
    [0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 0.0, 1.0],
    # Back Face
    [0.0, 0.0, -1.0], [0.0, 0.0, -1.0], [0.0, 0.0, -1.0], [0.0, 0.0, -1.0],
    # Left Face
    [-1.0, 0.0, 0.0], [-1.0, 0.0, 0.0], [-1.0, 0.0, 0.0], [-1.0, 0.0, 0.0],
    # Right Face
    [1.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 0.0, 0.0],
    # Top Face
    [0.0, 1.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0], [0.0, 1.0, 0.0],
    # Bottom Face
    [0.0, -1.0, 0.0], [0.0, -1.0, 0.0], [0.0, -1.0, 0.0], [0.0, -1.0, 0.0]
],dtype="f4")

cube_vertices = numpy.hstack((cubePositions, cubeNormals, cubeTexCoords))

cube_vbo = ctx.buffer(cube_vertices)

cube_indices = numpy.array([
    0,  1,  2,    2,  3,  0,  # Front Face triangles
    4,  5,  6,    6,  7,  4,  # Back Face triangles
    8,  9,  10,   10, 11, 8,  # Left Face triangles
    12, 13, 14,   14, 15, 12, # Right Face triangles
    16, 17, 18,   18, 19, 16, # Top Face triangles
    20, 21, 22,   22, 23, 20  # Bottom Face triangles
], dtype = 'i4')

cube_ibo = ctx.buffer(cube_indices)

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
    vec3 colorScaleFactor = (normal+1)/2;
    vec3 color = texture(texID, uv).rgb * colorScaleFactor;
    out_color = vec4(color,1);
}
'''
shader_program = ctx.program(vertex_shader = vShader_code, fragment_shader = fShader_code)

quad_vao = ctx.vertex_array(
    shader_program, [(cube_vbo, "3f 3f 2f", "position", "normal", "texCoords")],
    index_buffer= cube_ibo
)

v_matrix = glm.mat4(1)

FPS = 30
RENDER_INTERVAL = 1/FPS
last_render_time = 0.0
V_matrix = glm.mat4()
angle = 0
# Main render loop
while not glfw.window_should_close(window):
    glfw.wait_events_timeout(RENDER_INTERVAL) # glfw.poll_events()
    current_time = time.perf_counter()
    if current_time - last_render_time >= RENDER_INTERVAL:
        last_render_time = current_time
        
        ctx.clear(0.8, 0.2, 0.2)

        # continuously compute within the render loop
        p_matrix = glm.scale(glm.mat4(1), glm.vec3(1/(width/height), 1, -1))

        # rotation
        x_rotate = glm.rotate(glm.mat4(1), glm.radians(25), glm.vec3(1, 0, 0))
        m_matrix = x_rotate * glm.rotate(glm.mat4(1), glm.radians(angle), glm.vec3(0, 1, 0))
        

        #add draw/render code here
        texture.use(0)
        shader_program["texID"].value = 0
        shader_program["P"].write(p_matrix)
        shader_program["V"].write(v_matrix)
        shader_program["M"].write(m_matrix)
        quad_vao.render()
        if not pauseFlag:
            angle = angle + 1

        glfw.swap_buffers(window)
 
# Terminate GLFW safely
glfw.terminate()