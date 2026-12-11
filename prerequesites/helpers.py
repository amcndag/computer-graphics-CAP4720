# helpers.py
import numpy
import math
def get_obj_scene_bounds(scene):
    
    # Initialize boundaries with None
    min_x = min_y = min_z = float('inf')
    max_x = max_y = max_z = float('-inf')
    
    has_vertices = False

    # Iterate through all materials in the scene
    for name, material in scene.materials.items():
        # Identify the vertex layout (e.g., "T2F_N3F_V3F", "N3F_V3F", or "V3F")
        v_format = material.vertex_format
        vertices = material.vertices
        
        # Calculate stride (how many floats represent a single vertex entry)
        # Parse the format to find where the 3D position (V3F) starts
        formats = v_format.split('_')
        stride = sum(int(f[1]) for f in formats)
        
        # Find the starting offset index for the V3F component
        v3f_offset = 0
        for f in formats:
            if f.startswith('V'):
                break
            v3f_offset += int(f[1])

        # Step through the flat list extracting only X, Y, Z coordinates
        for i in range(0, len(vertices), stride):
            x = vertices[i + v3f_offset]
            y = vertices[i + v3f_offset + 1]
            z = vertices[i + v3f_offset + 2]
            
            has_vertices = True
            
            # Update bounding box coordinates
            if x < min_x: min_x = x
            if x > max_x: max_x = x
            if y < min_y: min_y = y
            if y > max_y: max_y = y
            if z < min_z: min_z = z
            if z > max_z: max_z = z

    if not has_vertices:
        return None
    size = (max_x - min_x, max_y - min_y, max_z - min_z)
    return {
        "min": (min_x, min_y, min_z),
        "max": (max_x, max_y, max_z),
        "center": ((min_x + max_x) / 2, (min_y + max_y) / 2, (min_z + max_z) / 2),
        "size": size,
        "dia": math.sqrt(size[0]*size[0]+size[1]*size[1]+size[2]*size[2])
    }

def get_unit_cube():
    # 24 unique vertices, each with 3 spatial coordinates [X, Y, Z]
    positions = numpy.array([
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
    
    # 24 unique lighting normals, each with 3 vector coordinates [X, Y, Z]
    normals = numpy.array([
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
    
    # 24 unique mapping coordinates, each with 2 mapping components [U, V]
    
    texCoords = numpy.array([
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
    
    
    faces = numpy.array([
        [0,  1,  2],    [2,  3,  0],  # Front Face triangles
        [4,  5,  6],    [6,  7,  4],  # Back Face triangles
        [8,  9,  10],   [10, 11, 8],  # Left Face triangles
        [12, 13, 14],   [14, 15, 12], # Right Face triangles
        [16, 17, 18],   [18, 19, 16], # Top Face triangles
        [20, 21, 22],   [22, 23, 20]  # Bottom Face triangles
    ], dtype = 'i4')

    return positions, normals, texCoords, faces


def extract_edges_from_faces(triangle_indices):
    """Parses a triangle index array to return a flat array of unique edges."""
    edges = set()
    
    # Step through indices 3 at a time (each triangle)
    for i in range(0, len(triangle_indices)):
        # Extract the 3 vertex indices for this triangle
        v0 = int(triangle_indices[i][0])
        v1 = int(triangle_indices[i][1])
        v2 = int(triangle_indices[i][2])
        
        # Form 3 explicit edge pairs, sorting each to avoid duplicates like (1,2) and (2,1)
        edges.add(tuple(sorted((v0, v1))))
        edges.add(tuple(sorted((v1, v2))))
        edges.add(tuple(sorted((v2, v0))))

    # Flatten the collected unique edges into a continuous 1D NumPy array
    return numpy.array(list(edges), dtype="i4")

def extract_edges_from_vertices(triangle_vertices, v_format):
    """Parses a triangle verted list, every consecutive 3 vertices of which define a triangle, adn returns a flat array of unique edges."""
    formats = v_format.split('_')
    stride = sum(int(f[1]) for f in formats)
    edges = []
    j = 0
    for i in range(0, len(triangle_vertices), 3*stride):
        edges.append((j,j+1))
        edges.append((j+1, j+2))
        edges.append((j+2,j))
        j = j + 3
    return numpy.array(edges, dtype="i4")
