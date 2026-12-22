"""Read-only scene manifest for stage gates. Run inside Blender with scripts/ on sys.path.

    import json, manifest
    data = manifest.scene_manifest(bpy.context.scene)
    open(path, "w").write(json.dumps(data, indent=2))

Reads evaluated geometry counts, materials, modifiers, rigs and animation. Changes nothing.
"""


def render_visible(scene):
    """Names of objects that reach the render, through object, collection and view layer switches."""
    names = set()

    def visit(layer):
        if layer.exclude or layer.collection.hide_render:
            return
        names.update(o.name for o in layer.collection.objects if not o.hide_render)
        for child in layer.children:
            visit(child)

    for view in scene.view_layers:
        if view.use:
            visit(view.layer_collection)
    return names


def _materials(obj):
    names = []
    for slot in getattr(obj, "material_slots", ()):
        mat = getattr(slot, "material", None)
        if mat is not None:
            names.append(mat.name)
    return names


def _mesh_counts(obj, depsgraph):
    if obj.type != "MESH":
        return None
    base = obj.data
    counts = {"vertices": len(base.vertices), "faces": len(base.polygons)}
    if depsgraph is not None:
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        try:
            counts["evaluated_faces"] = len(mesh.polygons)
        finally:
            evaluated.to_mesh_clear()
    counts["uv_layers"] = len(getattr(base, "uv_layers", ()))
    return counts


def _animation(obj):
    data = getattr(obj, "animation_data", None)
    action = getattr(data, "action", None) if data else None
    return action.name if action is not None else None


def scene_manifest(scene, depsgraph=None):
    if depsgraph is None:
        try:
            import bpy
            if scene == bpy.context.scene:
                depsgraph = bpy.context.evaluated_depsgraph_get()
        except ImportError:
            pass
    objects = []
    visible = render_visible(scene)
    for obj in scene.objects:
        item = {
            "name": obj.name,
            "type": obj.type,
            "visible_render": obj.name in visible,
            "collection": [c.name for c in obj.users_collection],
            "dimensions_m": [round(v, 4) for v in obj.dimensions],
            "materials": _materials(obj),
            "modifiers": [f"{m.type}:{m.name}" for m in getattr(obj, "modifiers", ())],
            "parent": obj.parent.name if obj.parent else None,
            "action": _animation(obj),
        }
        if getattr(obj, "instance_type", None) == "COLLECTION" and obj.instance_collection:
            item["instances"] = obj.instance_collection.name
        # evaluated_faces follows the viewport. Name modifiers that render at another subdivision level.
        levels = {m.name: [m.levels, m.render_levels] for m in getattr(obj, "modifiers", ())
                  if getattr(m, "levels", None) != getattr(m, "render_levels", None)}
        if levels:
            item["viewport_and_render_levels"] = levels
        counts = _mesh_counts(obj, depsgraph)
        if counts:
            item["mesh"] = counts
            item["vertex_groups"] = len(obj.vertex_groups)
        if obj.type == "ARMATURE":
            item["bones"] = len(obj.data.bones)
            item["limited_bones"] = sum(
                1 for b in obj.pose.bones
                if any(c.type in {"LIMIT_ROTATION", "LIMIT_LOCATION"} for c in b.constraints))
        objects.append(item)
    render = scene.render
    return {
        "scene": scene.name,
        "camera": scene.camera.name if scene.camera else None,
        "engine": render.engine,
        "resolution": [render.resolution_x, render.resolution_y, render.resolution_percentage],
        "fps": round(render.fps / render.fps_base, 3),
        "frames": [scene.frame_start, scene.frame_end],
        "display": scene.display_settings.display_device,
        "view_transform": scene.view_settings.view_transform,
        "look": scene.view_settings.look,
        "exposure": round(scene.view_settings.exposure, 3),
        "gamma": round(scene.view_settings.gamma, 3),
        "objects": objects,
    }
