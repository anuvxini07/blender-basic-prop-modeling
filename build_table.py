import bpy, os
from mathutils import Vector

# Start from an empty scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

def material(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = color
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = color
    return m

wood = material("Wood", (0.55, 0.33, 0.15, 1))
dark = material("DarkWood", (0.30, 0.17, 0.08, 1))

def box(name, size, loc, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)  # Apply scale
    o.data.materials.append(mat)
    return o

# Sizes in metres, from the reference sheet
box("Table_Top", (1.20, 0.70, 0.04), (0, 0, 0.73), wood)

lx, ly = 0.54, 0.29
for n, sx, sy in (("FL", -1, -1), ("FR", 1, -1), ("BL", -1, 1), ("BR", 1, 1)):
    box("Leg_" + n, (0.06, 0.06, 0.71), (sx * lx, sy * ly, 0.355), dark)

# Four thin rails under the top
box("Rail_Front", (1.02, 0.02, 0.08), (0, -0.31, 0.67), wood)
box("Rail_Back",  (1.02, 0.02, 0.08), (0,  0.31, 0.67), wood)
box("Rail_Left",  (0.02, 0.52, 0.08), (-0.53, 0, 0.67), wood)
box("Rail_Right", (0.02, 0.52, 0.08), ( 0.53, 0, 0.67), wood)

# Floor so the table has something to sit on
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
bpy.context.active_object.name = "Floor"
bpy.context.active_object.data.materials.append(material("Floor", (0.8, 0.8, 0.8, 1)))

# Light
bpy.ops.object.light_add(type='SUN', location=(3, -3, 5))
bpy.context.active_object.name = "Sun"
bpy.context.active_object.data.energy = 4

# Camera aimed at the middle of the table
bpy.ops.object.empty_add(location=(0, 0, 0.4))
target = bpy.context.active_object
target.name = "Cam_Target"
bpy.ops.object.camera_add(location=(2.2, -2.2, 1.5))
cam = bpy.context.active_object
cam.name = "Camera"
c = cam.constraints.new('TRACK_TO')
c.target = target
c.track_axis = 'TRACK_NEGATIVE_Z'
c.up_axis = 'UP_Y'
bpy.context.scene.camera = cam

# Render 2 stills from different angles (saved next to the .blend, or home folder)
folder = os.path.dirname(bpy.data.filepath) or os.path.expanduser("~")
scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
for name, loc in (("render_angle1.png", (2.2, -2.2, 1.5)),
                  ("render_angle2.png", (-2.0, -1.2, 0.5))):
    cam.location = loc
    scene.render.filepath = os.path.join(folder, name)
    bpy.ops.render.render(write_still=True)
    print("Saved", scene.render.filepath)
