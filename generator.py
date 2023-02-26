import open3d as o3d
import numpy as np
import math

# Example of parameters
'''
radius = 26.8  # radius of the cylinder
height = 297.5  # height of the cylinder
nb_motifs_h = 62.475  # number of motifs in height
nb_motifs_c = 34  # number of motifs around the cylinder
shape_path = "motif_ok.stl"  # path to the STL file of the shape
output_path = "cylinder.stl"  # path to the output file
'''

# Parameters
radius = float(input("Radius of the cylinder (mm): "))
height = float(input("Height of the cylinder (mm): "))
nb_motifs_h = float(input("Number of motifs in height: "))
nb_motifs_c = int(input("Number of motifs around the cylinder: "))
shape_path = input("Path to the STL file of the shape: ") + ".stl"
output_path = input("Path to the output file: ") + ".stl"

# Create the cylinder
cylinder_mesh = o3d.geometry.TriangleMesh.create_cylinder(radius=radius, height=height)
# Load the shape
shape_mesh = o3d.io.read_triangle_mesh(shape_path)
# we shift the radius shape in x
shape_mesh.translate(np.array([radius - 1.5, 0, -height / 2 - shape_mesh.get_min_bound()[2]]))
# we calculate the angle between each motif repetition
angle = (2 * math.pi) / nb_motifs_c
# we calculate the number of iterations (we round up nb_motifs_h to the next integer)
nb_iterations = math.ceil(nb_motifs_h) - 1 if nb_motifs_h % 1 not in [0, 0.0] else int(nb_motifs_h)
# z size of the shape
z = shape_mesh.get_max_bound()[2] - shape_mesh.get_min_bound()[2]
# we calculate the translation between each circular motif repetition
mod = nb_motifs_h % 1 if nb_motifs_h % 1 not in [0, 0.0] else 1
translation_z = (height - mod * z) / (nb_motifs_h // 1 - 1)

for u in range(nb_iterations - 1):
    # the shape is added to the cylinder n times by turning it 2pi/n
    for i in range(nb_motifs_c):
        shape_mesh.rotate(
            R=np.array([[math.cos(angle), -math.sin(angle), 0], [math.sin(angle), math.cos(angle), 0], [0, 0, 1]]),
            center=np.array([0, 0, 0]))
        cylinder_mesh += shape_mesh

    shape_mesh.rotate(R=np.array(
        [[math.cos(angle / 2), -math.sin(angle / 2), 0], [math.sin(angle / 2), math.cos(angle / 2), 0], [0, 0, 1]]),
        center=np.array([0, 0, 0]))
    shape_mesh.translate(np.array([0, 0, translation_z]))
    # we start again at 4.6743 mm above
    for i in range(nb_motifs_c):
        shape_mesh.rotate(
            R=np.array([[math.cos(angle), -math.sin(angle), 0], [math.sin(angle), math.cos(angle), 0], [0, 0, 1]]),
            center=np.array([0, 0, 0]))
        cylinder_mesh += shape_mesh

# we display the shape
o3d.visualization.draw_geometries([cylinder_mesh])

# solves errors in the calculation of normals
cylinder_mesh.remove_degenerate_triangles()
cylinder_mesh.remove_non_manifold_edges()
cylinder_mesh.remove_unreferenced_vertices()
cylinder_mesh.remove_duplicated_triangles()
cylinder_mesh.remove_duplicated_vertices()

# we save the shape with the normals
cylinder_mesh.compute_vertex_normals()
o3d.io.write_triangle_mesh(output_path, cylinder_mesh)
