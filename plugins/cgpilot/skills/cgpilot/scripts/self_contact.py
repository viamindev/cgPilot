"""Screen evaluated Blender surfaces for self-contact. No edits, saves or rendering.

Every non-neighbour triangle intersection is a candidate for review. Count and
location do not establish penetration depth, load, or acceptable seam overlap.
"""
from array import array
from collections import Counter
from contextlib import ExitStack
from itertools import combinations_with_replacement
from math import isfinite


def skinned(item):
    """Recognize the mesh records produced by manifest.scene_manifest."""
    return (item.get("type") == "MESH" and item.get("visible_render", True) and
            any(m.partition(":")[0] == "ARMATURE" for m in item.get("modifiers", [])))


def _triples(items):
    iterator = iter(items)
    return list(zip(iterator, iterator, iterator))


class _Surface:
    def __init__(self, obj, graph, stack):
        from mathutils.bvhtree import BVHTree

        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=graph)
        stack.callback(evaluated.to_mesh_clear)
        self.mesh = mesh
        self.name = obj.name
        # Apply the world transform only to the temporary copy.
        mesh.transform(evaluated.matrix_world)
        mesh.calc_loop_triangles()
        if not mesh.loop_triangles:
            raise ValueError(f"No evaluated triangles on {obj.name}")
        xyz = array('f', [0]) * (3 * len(mesh.vertices))
        mesh.vertices.foreach_get("co", xyz)
        indices = array('i', [0]) * (3 * len(mesh.loop_triangles))
        mesh.loop_triangles.foreach_get("vertices", indices)
        self.tri = _triples(indices)
        self.tree = BVHTree.FromPolygons(_triples(xyz), self.tri, all_triangles=True)
        deform = {b.name for m in obj.modifiers if m.type == 'ARMATURE' and m.object
                  and m.show_viewport and m.use_vertex_groups
                  for b in m.object.data.bones if b.use_deform}
        self.groups = {g.index: g.name for g in evaluated.vertex_groups if g.name in deform}
        self.slots = [slot.name for slot in evaluated.material_slots]
        self.labels = {}

    def label(self, index):
        # Bone labels aid localization only. Missing weights never remove triangles.
        if index not in self.labels:
            face = self.mesh.loop_triangles[index]
            mat = face.material_index
            slot = self.slots[mat] if mat < len(self.slots) else ""
            scores = Counter()
            for v in self.tri[index]:
                for group in self.mesh.vertices[v].groups:
                    if group.group in self.groups and group.weight > 0:
                        scores[self.groups[group.group]] += group.weight
            group = max(scores, key=scores.get, default="")
            self.labels[index] = (self.name, slot, group), face.polygon_index
        return self.labels[index]


def _hits(objects, graph):
    """Group by mesh, material and leading influence. Keep one face pair per group."""
    counts = {}
    with ExitStack() as stack:
        surfaces = [_Surface(obj, graph, stack) for obj in objects]
        for a, b in combinations_with_replacement(surfaces, 2):
            for i, j in a.tree.overlap(b.tree):
                if a is b and (i >= j or not set(a.tri[i]).isdisjoint(b.tri[j])):
                    continue
                (left, p), (right, q) = sorted((a.label(i), b.label(j)))
                pair = left, right
                if pair not in counts:
                    counts[pair] = [0, [p, q]]
                counts[pair][0] += 1
    return counts


def scan(scene, *, objects=None, first=None, last=None, substeps=1):
    """Return one JSON-compatible report. substeps=4 includes every quarter frame."""
    import bpy
    if scene != bpy.context.scene:
        raise ValueError("Use the active scene and view layer.")
    if objects is None:
        import manifest
        visible = manifest.render_visible(scene)
        objects = [o for o in scene.objects if o.type == 'MESH' and o.name in visible
                   and any(m.type == 'ARMATURE' for m in o.modifiers)]
    bpy.context.view_layer.update()
    objects = list(objects)
    if not objects or len(set(objects)) != len(objects) or any(
            o.type != 'MESH' or bpy.context.view_layer.objects.get(o.name) != o for o in objects):
        raise ValueError("Supply distinct mesh objects in the active view layer.")
    start = scene.frame_start if first is None else first
    end = scene.frame_end if last is None else last
    if (any(type(n) is not int for n in (start, end, substeps)) or
            substeps < 1 or end < start):
        raise ValueError("Give an ordered integer frame range and positive subdivisions.")
    restore = scene.frame_current, scene.frame_subframe
    samples = (end-start)*substeps + 1
    intervals, active = [], {}
    try:
        for i in range(samples):
            whole, fraction = divmod(i, substeps)
            scene.frame_set(start+whole, subframe=fraction/substeps)
            t = start + i/substeps
            current = {}
            for pair, (count, faces) in _hits(objects, bpy.context.evaluated_depsgraph_get()).items():
                run = active.get(pair)
                if run is None:
                    run = dict(a=pair[0], b=pair[1], first=t, triangles=0)
                    intervals.append(run)
                run["last"] = t
                if count > run["triangles"]:
                    run.update(peak=t, triangles=count, faces=faces)
                current[pair] = run
            active = current
    finally:
        scene.frame_set(restore[0], subframe=restore[1])
    intervals.sort(key=lambda hit: (hit["first"], hit["a"], hit["b"]))
    return dict(scene_frames=[scene.frame_start, scene.frame_end], frames=[start, end],
                substeps=substeps, samples=samples, meshes=[o.name for o in objects],
                intervals=intervals)


def validate(data, expected):
    """Refuse empty or partial coverage. Review each reported interval independently."""
    if not isinstance(data, dict):
        raise ValueError("Expected a contact report.")
    start, end = data["frames"]
    step = data["substeps"]
    if (any(type(i) is not int for i in (start, end, step, data["samples"])) or
            data["frames"] != data["scene_frames"] or step < 1 or end < start or
            data["samples"] != (end-start)*step+1):
        raise ValueError("Scan the full animation, including both endpoints.")
    meshes = data["meshes"]
    if (not isinstance(meshes, list) or not meshes or
            not all(isinstance(s, str) and s.strip() for s in meshes) or
            not set(expected).issubset(meshes)):
        raise ValueError("Cover every visible skinned mesh in the manifest.")
    if not isinstance(data["intervals"], list):
        raise ValueError("List candidate intervals, even when empty.")
    for run in data["intervals"]:
        for side in ("a", "b"):
            part = run[side]
            if (not isinstance(part, list) or len(part) != 3 or
                    not all(isinstance(x, str) for x in part) or part[0] not in meshes):
                raise ValueError("Identify both surfaces.")
        times = run["first"], run["peak"], run["last"]
        if (not all(type(v) in (float, int) and isfinite(v) for v in times)
                or not start <= times[0] <= times[1] <= times[2] <= end
                or type(run["triangles"]) is not int or run["triangles"] <= 0
                or len(run["faces"]) != 2 or not all(type(v) is int and v >= 0 for v in run["faces"])):
            raise ValueError("Check interval frames, count and face IDs.")
