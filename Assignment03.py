# Assignment 3
# render an image and render a texture quad
# uses the pillow package

import glfw
import moderngl
import numpy
import time
# Add any other required package below
from PIL import Image

glfw.init()

window = glfw.create_window(1280, 720, "Assignment 3: Amanda Go", None, None)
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

#1. Keyinput callback
def key_callback(window, key, scancode, action, mods):
  if key == glfw.KEY_ESCAPE and action == glfw.PRESS:
      glfw.set_window_should_close(window, True)

glfw.set_key_callback(window, key_callback)

#2. Window resize callback
def framebuffer_size_callback(window, w, h):
    global width, height
    width = w
    height = h
    # 1. Update the ModernGL viewport size
    ctx.viewport = (0, 0, width, height)
    
    # 2. Avoid division by zero if window is minimized
    if height == 0:
        height = 1
    
glfw.set_framebuffer_size_callback(window, framebuffer_size_callback)

# importing the image file
filename = "IotaPhiTheta.png"
img = Image.open(filename).convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM) # need to flip the image

texture = ctx.texture(img.size, components=4, data=img.tobytes())

quad_positions = numpy.array([
     [0.8,  0.8, 0], # Top right
     [-0.8,  0.8, 0], # Top left
     [-0.8, -0.8, 0], # Bottom left
     [0.8, -0.8, 0]  # Bottom right
], dtype='f4')
# position coords

quad_text_coords = numpy.array([
     [1, 1], # Top right
     [0, 1], # Top left
     [0, 0], # Bottom left
     [1, 0]  # Bottom right
], dtype='f4') #*5-2 (not part of assignment)
# texture coords

quad_vertices = numpy.hstack((quad_positions, quad_text_coords))

quad_vbo = ctx.buffer(quad_vertices)

quad_indices = numpy.array([
    0, 1, 2, 
    2, 3, 0
], dtype = 'i4')

quad_ibo = ctx.buffer(quad_indices)

# vertex shader
vShader_code = '''
#version 330 core
in vec3 position;
in vec2 texCoords;

out vec2 uv;

void main(){
    uv = texCoords;
    gl_Position = vec4(position, 1);
}
'''

# fragment shader
fShader_code = '''
#version 330 core
uniform sampler2D texID;
in vec2 uv;

out vec4 out_color;
void main(){
    out_color = texture(texID, uv);
}
'''
shader_program = ctx.program(vertex_shader = vShader_code, fragment_shader = fShader_code)

quad_vao = ctx.vertex_array(
    shader_program, [(quad_vbo, "3f 2f", "position", "texCoords")],
    index_buffer= quad_ibo
)

FPS = 5
RENDER_INTERVAL = 1/FPS
last_render_time = 0.0
# Main render loop
while not glfw.window_should_close(window):
    glfw.wait_events_timeout(RENDER_INTERVAL) # glfw.poll_events()
    current_time = time.perf_counter()
    if current_time - last_render_time >= RENDER_INTERVAL:
        last_render_time = current_time
        
        ctx.clear(0.8, 0.2, 0.2)

        texture.use(0)
        shader_program["texID"].value = 0
        quad_vao.render()

        glfw.swap_buffers(window)
 
# Terminate GLFW safely
glfw.terminate()