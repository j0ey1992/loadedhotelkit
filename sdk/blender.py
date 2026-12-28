"""A one-tile Blender source for the Loaded Studio SDK. Run via the model command."""
import math
from pathlib import Path
import sys
import bpy

mode, source, target = sys.argv[sys.argv.index("--") + 1:]
output = Path(target)


def material(name, color, metal=0.0, rough=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1)
    surface = m.node_tree.nodes.get("Principled BSDF")
    surface.inputs["Base Color"].default_value = (*color, 1)
    surface.inputs["Metallic"].default_value = metal
    surface.inputs["Roughness"].default_value = rough
    return m


def starter():
    # Open metal loop with a floating, faceted cut stone. Every band and
    # stone facet remains an editable mesh. Z is up, one grid unit is a tile.
    gold = material("Marigold", (.98, .38, .045), .42)
    pale = material("Sunlit bevel", (1, .72, .23), .28)
    ink = material("Blackened brass", (.045, .035, .11), .35)
    stone = [material("Clearwater", (.01, .8, .75)), material("Blue ice", (.16, .95, 1)),
             material("Deep blue", (.02, .21, .62)), material("Facet", (.03, .6, .96))]

    def edge(name, z, r, thick, mat):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=thick, location=(0, 0, z))
        o = bpy.context.object
        o.name = name
        o.data.materials.append(mat)
        bevel = o.modifiers.new("Glint", 'BEVEL')
        bevel.width = .009
        bevel.segments = 2

    for item in [("Foot", .041, .34, .082, ink), ("Gold heel", .094, .347, .03, gold),
                 ("Inlay", .13, .287, .05, ink), ("Crown", .16, .24, .021, pale)]:
        edge(*item)
    for i, (radius, thick, mat) in enumerate([(.43, .045, gold), (.386, .015, pale)]):
        bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=8,
                                      major_radius=radius, minor_radius=thick,
                                      location=(0, 0, .57), rotation=(math.pi / 2, 0, 0))
        ring = bpy.context.object
        ring.name = ["Aureole", "Fillet"][i]
        ring.data.materials.append(mat)
    vertices = [(0, 0, .257), (0, 0, .91)]
    for z, radius, offset in [(.54, .24, 0), (.65, .17, .5)]:
        for i in range(6):
            a = (i + offset) * math.pi / 3
            vertices.append((radius * math.cos(a), radius * math.sin(a), z))
    faces = []
    for i in range(6):
        a, b = 2 + i, 2 + (i + 1) % 6
        faces += [(0, b, a), (a, b, a + 6), (a + 6, b, b + 6), (1, a + 6, b + 6)]
    mesh = bpy.data.meshes.new("Crown cut")
    mesh.from_pydata(vertices, [], faces)
    for m in stone:
        mesh.materials.append(m)
    for i, p in enumerate(mesh.polygons):
        p.material_index = (i + i // 4) % 4
    obj = bpy.data.objects.new("Ocean shard", mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active = obj
    bpy.context.scene.unit_settings.system = 'METRIC'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.shading.color_type = 'MATERIAL'
                space.region_3d.view_distance = 2.7
                space.region_3d.view_location = (0, 0, .55)
                space.region_3d.view_perspective = 'ORTHO'
                space.region_3d.view_rotation = (0.800103, 0.461940, 0.191342, 0.331414)


if mode in ("new", "import"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if mode == "new":
        starter()
    else:
        bpy.ops.import_scene.gltf(filepath=str(output.with_name('import.glb')))
        bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=source, compress=True)
elif mode != "export":
    raise ValueError("Unknown model operation")

if not any(o.type == 'MESH' and o.visible_get() for o in bpy.context.scene.objects):
    raise ValueError("Include a visible mesh in the scene.")
bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_visible=True,
                         export_yup=True, export_apply=True, export_animations=False,
                         export_skins=False, export_morph=False,
                         export_cameras=False, export_lights=False, export_extras=False,
                         export_image_format='AUTO', export_materials='EXPORT')
