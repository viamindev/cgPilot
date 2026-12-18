"""Read-only scene manifest for stage gates. Run inside Blender with scripts/ on sys.path.

    import json, manifest
    data = manifest.scene_manifest(bpy.context.scene)
    open(path, "w").write(json.dumps(data, indent=2))

Reads evaluated geometry counts, materials, modifiers, rigs and animation. Changes nothing.
"""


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
    objects = []
    for obj in scene.objects:
        item = {
            "name": obj.name,
            "type": obj.type,
            "visible_render": not obj.hide_render,
            "collection": [c.name for c in obj.users_collection],
            "dimensions_m": [round(v, 4) for v in obj.dimensions],
            "materials": _materials(obj),
            "modifiers": [f"{m.type}:{m.name}" for m in getattr(obj, "modifiers", ())],
            "parent": obj.parent.name if obj.parent else None,
            "action": _animation(obj),
        }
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
        "view_transform": scene.view_settings.view_transform,
        "objects": objects,
    }
