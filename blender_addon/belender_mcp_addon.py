bl_info = {
    "name": "Belender MCP (WebSocket)",
    "author": "Belender",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Belender",
    "description": "Send a prompt to the Belender MCP server and build the scene from returned actions",
    "category": "3D View",
}

import json
import bpy
from bpy.props import StringProperty
from mathutils import Vector


def _require_ws_client():
    try:
        # pip install websocket-client
        from websocket import create_connection  # type: ignore
    except Exception:
        return None
    return create_connection


def _clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False, confirm=False)

    # Also clear unused data blocks (optional but helps in repeats)
    for datablock in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for item in list(datablock):
            if item.users == 0:
                datablock.remove(item)


def _add_object(action):
    obj_type = (action.get("object_type") or "cube").lower()
    loc = action.get("location") or [0, 0, 0]
    rot = action.get("rotation_euler") or [0, 0, 0]
    scale = action.get("scale") or [1, 1, 1]

    if obj_type == "cube":
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    elif obj_type == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(location=loc, rotation=rot)
    elif obj_type == "plane":
        bpy.ops.mesh.primitive_plane_add(location=loc, rotation=rot)
    elif obj_type == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(location=loc, rotation=rot)
    elif obj_type == "cone":
        bpy.ops.mesh.primitive_cone_add(location=loc, rotation=rot)
    elif obj_type == "torus":
        bpy.ops.mesh.primitive_torus_add(location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)

    obj = bpy.context.active_object
    if not obj:
        return

    name = action.get("name")
    if isinstance(name, str) and name.strip():
        obj.name = name.strip()

    obj.scale = Vector(scale)


def _add_light(action):
    light_type = (action.get("light_type") or "SUN").upper()
    name = action.get("name") or "Light"
    loc = action.get("location") or [3, -3, 5]
    rot = action.get("rotation_euler") or [0, 0, 0]
    energy = float(action.get("energy") or 5.0)
    color = action.get("color") or [1, 1, 1]

    bpy.ops.object.light_add(type=light_type, location=loc, rotation=rot)
    obj = bpy.context.active_object
    if not obj or not obj.data:
        return

    obj.name = str(name)
    obj.data.energy = energy
    try:
        obj.data.color = color[:3]
    except Exception:
        pass


def _set_world(action):
    color = action.get("color") or [0.02, 0.02, 0.02]
    strength = float(action.get("strength") or 1.0)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world

    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links

    nodes.clear()
    n_bg = nodes.new(type="ShaderNodeBackground")
    n_out = nodes.new(type="ShaderNodeOutputWorld")
    n_bg.inputs["Color"].default_value = (float(color[0]), float(color[1]), float(color[2]), 1.0)
    n_bg.inputs["Strength"].default_value = strength
    links.new(n_bg.outputs["Background"], n_out.inputs["Surface"])


def _apply_material(action):
    target = action.get("target") or "Active"
    mat_name = action.get("material_name") or "BelenderMaterial"
    base_color = action.get("base_color") or [0.8, 0.8, 0.8, 1.0]
    metallic = float(action.get("metallic") or 0.0)
    roughness = float(action.get("roughness") or 0.5)
    emission_color = action.get("emission_color") or [0, 0, 0]
    emission_strength = float(action.get("emission_strength") or 0.0)

    obj = None
    if target == "Active":
        obj = bpy.context.active_object
    else:
        obj = bpy.data.objects.get(str(target))
        if obj is None:
            obj = bpy.context.active_object

    if obj is None:
        return

    mat = bpy.data.materials.get(str(mat_name))
    if mat is None:
        mat = bpy.data.materials.new(str(mat_name))

    mat.use_nodes = True
    nodes = mat.node_tree.nodes

    # Use Principled BSDF if present
    bsdf = nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")

    bsdf.inputs["Base Color"].default_value = (
        float(base_color[0]),
        float(base_color[1]),
        float(base_color[2]),
        float(base_color[3] if len(base_color) > 3 else 1.0),
    )
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness

    try:
        bsdf.inputs["Emission Color"].default_value = (
            float(emission_color[0]),
            float(emission_color[1]),
            float(emission_color[2]),
            1.0,
        )
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    except Exception:
        # Older Blender versions may not expose these sockets
        pass

    # Assign material to object
    if obj.data and hasattr(obj.data, "materials"):
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)


def _set_camera(action):
    loc = action.get("location") or [3, -3, 2]
    look_at = action.get("look_at") or [0, 0, 0]
    lens_mm = float(action.get("lens_mm") or 50.0)

    bpy.ops.object.camera_add(location=loc)
    cam_obj = bpy.context.active_object
    if not cam_obj or not cam_obj.data:
        return

    cam_obj.data.lens = lens_mm
    bpy.context.scene.camera = cam_obj

    # Rotate camera to look at target (approx)
    direction = Vector(look_at) - cam_obj.location
    if direction.length > 0:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def apply_actions(actions):
    for action in actions:
        a_type = action.get("type")
        if a_type == "clear_scene":
            _clear_scene()
        elif a_type == "add_object":
            _add_object(action)
        elif a_type == "add_light":
            _add_light(action)
        elif a_type == "set_world":
            _set_world(action)
        elif a_type == "apply_material":
            _apply_material(action)
        elif a_type == "set_camera":
            _set_camera(action)


class BELENDER_OT_generate_scene(bpy.types.Operator):
    bl_idname = "belender.generate_scene"
    bl_label = "Generate Scene"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        create_connection = _require_ws_client()
        if create_connection is None:
            self.report(
                {"ERROR"},
                "Missing dependency: websocket-client. Install it in Blender's Python (see INSTALL.md).",
            )
            return {"CANCELLED"}

        url = context.scene.belender_mcp_server_url.strip()
        prompt = context.scene.belender_mcp_prompt.strip()
        if not url or not prompt:
            self.report({"ERROR"}, "Please set Server URL and Prompt.")
            return {"CANCELLED"}

        payload = {"type": "prompt", "content": prompt}

        try:
            ws = create_connection(url, timeout=60)
            ws.send(json.dumps(payload))
            raw = ws.recv()
            ws.close()
        except Exception as e:
            self.report({"ERROR"}, f"WebSocket error: {e}")
            return {"CANCELLED"}

        try:
            data = json.loads(raw)
        except Exception:
            self.report({"ERROR"}, "Server returned invalid JSON.")
            return {"CANCELLED"}

        if "error" in data:
            self.report({"ERROR"}, f"Server error: {data['error']}")
            return {"CANCELLED"}

        actions = data.get("actions") or []
        if not isinstance(actions, list):
            self.report({"ERROR"}, "Server response missing 'actions' array.")
            return {"CANCELLED"}

        try:
            apply_actions(actions)
        except Exception as e:
            self.report({"ERROR"}, f"Failed applying actions: {e}")
            return {"CANCELLED"}

        return {"FINISHED"}


class BELENDER_PT_panel(bpy.types.Panel):
    bl_label = "Belender MCP"
    bl_idname = "BELENDER_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Belender"

    def draw(self, context):
        layout = self.layout
        layout.prop(context.scene, "belender_mcp_server_url")
        layout.prop(context.scene, "belender_mcp_prompt")
        layout.operator("belender.generate_scene", icon="OUTLINER_OB_GROUP_INSTANCE")


classes = (BELENDER_OT_generate_scene, BELENDER_PT_panel)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.belender_mcp_server_url = StringProperty(
        name="Server URL",
        default="ws://localhost:3000",
    )
    bpy.types.Scene.belender_mcp_prompt = StringProperty(
        name="Prompt",
        default="A red cube on a plane with studio lighting",
        description="Describe the scene you want to generate",
    )


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

    del bpy.types.Scene.belender_mcp_server_url
    del bpy.types.Scene.belender_mcp_prompt


if __name__ == "__main__":
    register()

