"""Session-only controls for a model opened by Loaded Studio.

Only a GLB is handed back. Studio checks it before updating the active asset.
No sockets, add-on installation, user preferences or remote services.
"""
import os
from pathlib import Path
import re
import sys
import tempfile

import bpy


source = Path(sys.argv[sys.argv.index("--") + 1]).absolute()
root = source.parent.parent
assets = root / "assets"
target = assets / (".studio-" + source.stem + ".glb")


def check_path():
    if not source.is_absolute() or source.suffix != ".blend" or source.parent.name != "source":
        raise ValueError("Use Edit in Blender on a Studio project.")
    if not re.fullmatch(r"[a-z][a-z0-9_-]{0,47}", source.stem):
        raise ValueError("Invalid Studio model name.")
    if Path(bpy.data.filepath).absolute() != source:
        raise ValueError("The active file changed. Reopen the original source through Studio.")
    for path in [root, source.parent, assets, source]:
        if not path.exists() or path.is_symlink() or path.resolve() != path:
            raise ValueError("Use regular local project files.")
    if not source.is_file() or source.stat().st_nlink != 1 or not assets.is_dir():
        raise ValueError("Use regular local project files.")


def send():
    check_path()
    if not any(o.type == "MESH" and o.visible_get() for o in bpy.context.scene.objects):
        raise ValueError("Include a visible mesh in the scene.")
    if "FINISHED" not in bpy.ops.wm.save_as_mainfile(filepath=str(source), compress=True):
        raise ValueError("The Blender source could not be saved.")
    with tempfile.TemporaryDirectory(prefix=".studio-", dir=assets) as scratch:
        out = Path(scratch) / "model.glb"
        result = bpy.ops.export_scene.gltf(
            filepath=str(out), export_format="GLB", use_visible=True,
            export_yup=True, export_apply=True, export_animations=False, export_skins=False,
            export_morph=False, export_cameras=False, export_lights=False, export_extras=False,
            export_image_format="AUTO", export_materials="EXPORT")
        if "FINISHED" not in result or not out.is_file() or out.stat().st_size > 12 * 1024 * 1024:
            raise ValueError("Export a static model under 12 MiB.")
        check_path()
        os.replace(out, target)


class LOADED_OT_send(bpy.types.Operator):
    bl_idname = "loaded.send_project"
    bl_label = "Send to Studio"
    bl_description = "Save this source and send a GLB to the open Loaded Studio project"

    @classmethod
    def poll(cls, context):
        return bool(bpy.data.filepath and Path(bpy.data.filepath).absolute() == source)

    def execute(self, context):
        try:
            send()
        except Exception as error:
            self.report({"ERROR"}, str(error)[:180])
            return {"CANCELLED"}
        self.report({"INFO"}, "Saved. Check the model in Loaded Studio.")
        return {"FINISHED"}


class LOADED_PT_studio(bpy.types.Panel):
    bl_label = "Loaded Studio"
    bl_idname = "LOADED_PT_studio"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Loaded"

    def draw(self, context):
        self.layout.label(text=source.name, icon="FILE_BLEND")
        self.layout.operator(LOADED_OT_send.bl_idname, icon="EXPORT")


def topbar(self, context):
    self.layout.operator(LOADED_OT_send.bl_idname, icon="EXPORT")


check_path()
bpy.utils.register_class(LOADED_OT_send)
bpy.utils.register_class(LOADED_PT_studio)
bpy.types.TOPBAR_MT_editor_menus.append(topbar)
